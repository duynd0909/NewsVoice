# Troubleshooting Guide

Common issues and solutions for NewsVoice setup.

## Installation Issues

### psycopg2-binary Installation Failed

**Error**: `Error: pg_config executable not found`

This is a common issue on macOS, especially with Python 3.13.

#### Solution 1: Use the fix script (Recommended)

```bash
./scripts/utils/fix_psycopg2.sh
```

#### Solution 2: Install PostgreSQL via Homebrew (macOS)

```bash
brew install postgresql
cd backend
source venv/bin/activate
pip install psycopg2-binary --no-cache-dir --upgrade
pip install -r requirements.txt
```

#### Solution 3: SQLAlchemy Python 3.13 Compatibility

If you see `AssertionError: Class <class 'sqlalchemy.sql.elements.SQLCoreOperations'>` errors:

```bash
cd backend
source venv/bin/activate
pip install --upgrade sqlalchemy>=2.0.25
```

SQLAlchemy 2.0.23 is incompatible with Python 3.13. Version 2.0.25+ has Python 3.13 support.

### FastAPI/Pydantic Python 3.13 Compatibility

If you see `AttributeError: 'FieldInfo' object has no attribute 'in_'` errors:

```bash
cd backend
source venv/bin/activate
pip install --upgrade \
    "fastapi>=0.109.0" \
    "pydantic>=2.6.0" \
    "pydantic-settings>=2.2.0" \
    "uvicorn[standard]>=0.27.0"
```

FastAPI 0.104.1 and Pydantic 2.5.0 have compatibility issues with Python 3.13. Use the versions above for Python 3.13 support.

Or run the fix script:

```bash
./scripts/utils/fix_sqlalchemy.sh
```

#### Solution 4: Use Python 3.11 or 3.12

Python 3.13 is very new and some packages may not have full support yet.

```bash
# Install Python 3.11 or 3.12
brew install python@3.11

# Create venv with specific Python version
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Solution 4: Install PostgreSQL development libraries

**Linux (Ubuntu/Debian):**

```bash
sudo apt-get install libpq-dev python3-dev
pip install psycopg2-binary
```

**macOS:**

```bash
brew install postgresql
export PATH="/opt/homebrew/opt/postgresql/bin:$PATH"
pip install psycopg2-binary
```

## Database Connection Issues

### PostgreSQL not running

```bash
# macOS (Homebrew)
brew services start postgresql

# Linux (systemd)
sudo systemctl start postgresql

# Docker
docker-compose up -d postgres
```

### Connection refused

- Check if PostgreSQL is running: `pg_isready`
- Verify DATABASE_URL in `.env` file
- Check PostgreSQL is listening on correct port (default: 5432)

### Authentication failed

- Verify username and password in DATABASE_URL
- Check PostgreSQL authentication settings in `pg_hba.conf`

## API Key Issues

### OpenAI API Key

1. Get your API key from https://platform.openai.com/api-keys
2. Add to `backend/.env`:
   ```
   OPENAI_API_KEY=sk-your-key-here
   ```

### API Quota/Billing

- Check your OpenAI account billing and usage limits
- Verify API key is active
- Check rate limits if requests are being rejected

## Frontend Can't Connect to Backend

### CORS Errors

- Verify `CORS_ORIGINS` in `backend/.env` includes frontend URL
- Check backend is running: `curl http://localhost:8000/health`

### Connection Refused

- Ensure backend is running: `uvicorn app.main:app --reload`
- Check `NEXT_PUBLIC_API_URL` in `frontend/.env.local`
- For mobile, use your computer's IP address instead of `localhost`

## Mobile App Issues

### Cannot connect to backend

1. Use your computer's local IP instead of `localhost`:

   ```bash
   # Find your IP (macOS/Linux)
   ifconfig | grep "inet " | grep -v 127.0.0.1

   # Then in mobile/.env
   EXPO_PUBLIC_API_URL=http://YOUR_IP:8000
   ```

2. Ensure backend allows connections from your network
3. Check firewall settings

### Expo build errors

```bash
# Clear Expo cache
expo start -c

# Clear node_modules
rm -rf node_modules
npm install
```

## Docker Issues

### Port already in use

```bash
# Find process using port
lsof -i :8000  # Backend
lsof -i :3000  # Frontend
lsof -i :5432  # PostgreSQL

# Kill process or change port in docker-compose.yml
```

### Docker build fails

```bash
# Rebuild without cache
docker-compose build --no-cache

# Check Docker logs
docker-compose logs
```

## Python Version Issues

### Wrong Python version

```bash
# Check version
python3 --version

# Should be 3.10 or higher
# Install correct version
brew install python@3.11
```

### Virtual environment issues

```bash
# Remove old venv and recreate
cd backend
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Node.js Issues

### Version mismatch

```bash
# Use nvm to manage Node versions
nvm install 18
nvm use 18
```

### npm install fails

```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

## Common Errors

### Module not found

- Ensure virtual environment is activated (backend)
- Run `npm install` in frontend/mobile directories
- Check import paths are correct

### Permission denied

```bash
# Make scripts executable
chmod +x scripts/**/*.sh

# Fix file permissions
chmod -R 755 .
```

### Port conflicts

- Change ports in configuration files
- Stop conflicting services
- Use different ports in docker-compose.yml

## Getting Help

1. Check logs:

   - Backend: Check terminal output
   - Frontend: Browser console and terminal
   - Mobile: Expo logs (`expo start`)

2. Verify environment files:

   - Backend: `backend/.env`
   - Frontend: `frontend/.env.local`
   - Mobile: `mobile/.env`

3. Test components individually:

   - Backend: `curl http://localhost:8000/health`
   - Frontend: Open browser to `http://localhost:3000`
   - Mobile: Run `expo start` and check logs

4. Check GitHub Issues or create a new issue with:
   - Error messages
   - Your OS and versions
   - Steps to reproduce
