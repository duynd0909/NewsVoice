# NewsVoice Scripts

Utility scripts for development, deployment, and testing.

## Installation Scripts

### `install.sh` or `utils/install_dependencies.sh`
Installs all dependencies for backend, frontend, and mobile.

```bash
# From project root
./scripts/install.sh

# Or directly
./scripts/utils/install_dependencies.sh
```

This script will:
- Create Python virtual environment for backend
- Install all Python dependencies
- Install all Node.js dependencies for frontend
- Install all Node.js dependencies for mobile
- Provide summary and next steps

### Individual Install Scripts

You can also install dependencies for individual components:

```bash
# Backend only
./scripts/utils/install_backend_deps.sh

# Frontend only
./scripts/utils/install_frontend_deps.sh

# Mobile only
./scripts/utils/install_mobile_deps.sh
```

## Setup Scripts

### `utils/setup_env.sh`
Creates environment files from templates for backend, frontend, and mobile.

```bash
./scripts/utils/setup_env.sh
```

### `utils/check_dependencies.sh`
Checks if all required dependencies are installed.

```bash
./scripts/utils/check_dependencies.sh
```

### `utils/create_db.sh`
Creates PostgreSQL database for NewsVoice.

```bash
./scripts/utils/create_db.sh
```

### `utils/fix_psycopg2.sh`
Fixes psycopg2-binary installation issues (common on macOS with Python 3.13).

```bash
./scripts/utils/fix_psycopg2.sh
```

This script will attempt multiple methods to install psycopg2-binary:
- Upgrading pip and installing with no cache
- Installing PostgreSQL and using psycopg2 (non-binary)
- Installing PostgreSQL via Homebrew (macOS)

### `utils/fix_sqlalchemy.sh`
Fixes Python 3.13 compatibility issues (SQLAlchemy, FastAPI, Pydantic).

```bash
./scripts/utils/fix_sqlalchemy.sh
```

Upgrades packages to Python 3.13 compatible versions:
- SQLAlchemy >= 2.0.25
- FastAPI >= 0.109.0
- Pydantic >= 2.6.0
- Pydantic-Settings >= 2.2.0
- Uvicorn >= 0.27.0

## Deployment Scripts

### `deploy/deploy_backend.sh`
Deploys the backend application.

```bash
# Development
./scripts/deploy/deploy_backend.sh

# Production
./scripts/deploy/deploy_backend.sh production
```

### `deploy/deploy_frontend.sh`
Deploys the frontend application.

```bash
# Development
./scripts/deploy/deploy_frontend.sh

# Production
./scripts/deploy/deploy_frontend.sh production
```

### `deploy/deploy_all.sh`
Deploys both backend and frontend.

```bash
./scripts/deploy/deploy_all.sh
```

## Testing Scripts

### `test/run_backend_tests.sh`
Runs backend Python tests using pytest.

```bash
./scripts/test/run_backend_tests.sh
```

### `test/run_frontend_tests.sh`
Runs frontend tests.

```bash
./scripts/test/run_frontend_tests.sh
```

### `test/run_all_tests.sh`
Runs all tests (backend and frontend).

```bash
./scripts/test/run_all_tests.sh
```

## Development Scripts

### `start_dev.sh`
Starts both backend and frontend development servers concurrently.

```bash
./scripts/start_dev.sh
```

## CI/CD

GitHub Actions workflow is configured in `.github/workflows/ci.yml` for:
- Automated testing on push/PR
- Linting
- Building

## Making Scripts Executable

If scripts are not executable, run:

```bash
chmod +x scripts/**/*.sh
```

