"""
Authentication endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.core.config import settings
from app.core.database import get_db
from app.models.user import User
from pydantic import BaseModel, EmailStr
import logging

logger = logging.getLogger(__name__)
# Enable debug logging for auth module
logger.setLevel(logging.DEBUG)

# Patch bcrypt.hashpw to automatically truncate passwords longer than 72 bytes
# This fixes the issue where passlib's bug detection (and other code) uses passwords longer than 72 bytes
def _patch_bcrypt_hashpw():
    """Patch bcrypt.hashpw to automatically handle 72-byte password limit"""
    try:
        import bcrypt as _bcrypt_module
        
        # Only patch if not already patched
        if hasattr(_bcrypt_module.hashpw, '_patched_72byte'):
            return
        
        original_hashpw = _bcrypt_module.hashpw
        
        def safe_hashpw(secret, salt):
            """Wrapper that truncates passwords to 72 bytes before hashing"""
            # Truncate secret to 72 bytes if it's longer
            if isinstance(secret, bytes):
                if len(secret) > 72:
                    secret = secret[:72]
            elif isinstance(secret, str):
                secret_bytes = secret.encode('utf-8')
                if len(secret_bytes) > 72:
                    secret_bytes = secret_bytes[:72]
                    secret = secret_bytes
            return original_hashpw(secret, salt)
        
        # Mark as patched to avoid double-patching
        safe_hashpw._patched_72byte = True
        _bcrypt_module.hashpw = safe_hashpw
        logger.info("✓ Patched bcrypt.hashpw to handle 72-byte password limit")
    except ImportError:
        # bcrypt module not available yet, will be imported later
        pass
    except Exception as e:
        logger.warning(f"Could not patch bcrypt.hashpw: {e}")

# Apply patch before creating CryptContext
_patch_bcrypt_hashpw()

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")

# Configure CryptContext with bcrypt
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)

# Try to patch again after passlib has imported bcrypt
# This handles the case where bcrypt wasn't imported when we first tried to patch
try:
    import bcrypt as _bcrypt_check
    if not hasattr(_bcrypt_check.hashpw, '_patched_72byte'):
        _patch_bcrypt_hashpw()
except Exception:
    pass


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    
    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password
    
    Note: bcrypt has a 72-byte limit. Passwords longer than 72 bytes will be truncated.
    This is safe as most passwords are much shorter, and bcrypt truncates internally anyway.
    """
    # Truncate to 72 bytes to avoid bcrypt errors
    if isinstance(password, str):
        password_bytes = password.encode('utf-8')
    else:
        password_bytes = password
    
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
        password = password_bytes.decode('utf-8', errors='ignore')
    
    try:
        return pwd_context.hash(password)
    except ValueError as e:
        # Handle bcrypt 72-byte limit errors during backend detection
        if "cannot be longer than 72 bytes" in str(e):
            # Retry with a shorter password (shouldn't happen due to truncation above,
            # but handle it just in case)
            if len(password_bytes) > 72:
                password_bytes = password_bytes[:72]
                password = password_bytes.decode('utf-8', errors='ignore')
            return pwd_context.hash(password)
        raise


def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get current authenticated user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Log token presence (first few chars only for security)
    if token:
        logger.debug(f"Token received: {token[:10]}... (length: {len(token)})")
    else:
        logger.error("No token provided in request")
        raise credentials_exception
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id_raw = payload.get("sub")
        if user_id_raw is None:
            logger.error("Token missing 'sub' field")
            raise credentials_exception
        
        # Convert user_id to int (JWT payload might have it as string)
        try:
            user_id = int(user_id_raw)
            logger.debug(f"Extracted user_id: {user_id}")
        except (ValueError, TypeError):
            logger.error(f"Invalid user_id format in token: {user_id_raw} (type: {type(user_id_raw)})")
            raise credentials_exception
            
    except JWTError as e:
        logger.error(f"JWT decode error: {str(e)}")
        raise credentials_exception
    except Exception as e:
        logger.error(f"Unexpected error during token validation: {type(e).__name__}: {str(e)}")
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        logger.error(f"User not found with id: {user_id}")
        raise credentials_exception
    
    if not user.is_active:
        logger.warning(f"Attempted access by inactive user: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    logger.debug(f"User authenticated successfully: {user.email} (id: {user.id})")
    return user


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = get_password_hash(user_data.password)
    user = User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hashed_password
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/token", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Login and get access token"""
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user

