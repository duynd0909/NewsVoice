#!/bin/bash
# Helper script to fix psycopg2-binary installation issues

set -e

echo "🔧 Fixing psycopg2-binary installation..."

cd ../../backend

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Run install script first."
    exit 1
fi

source venv/bin/activate

echo "Attempting to install psycopg2-binary..."

# Method 1: Try upgrading pip and installing with no cache
echo "Method 1: Upgrading pip and installing with no cache..."
pip install --upgrade pip setuptools wheel
pip install psycopg2-binary --no-cache-dir --upgrade

if [ $? -eq 0 ]; then
    echo "✅ psycopg2-binary installed successfully!"
    echo "Installing remaining requirements..."
    pip install -r requirements.txt
    deactivate
    exit 0
fi

# Method 2: Check if PostgreSQL is installed
echo ""
echo "Method 2: Checking for PostgreSQL installation..."
if command -v pg_config &> /dev/null; then
    echo "✓ PostgreSQL found, installing psycopg2 (non-binary)..."
    pip uninstall -y psycopg2-binary 2>/dev/null || true
    pip install psycopg2 --no-cache-dir
    pip install -r requirements.txt
    deactivate
    exit 0
else
    echo "⚠️  PostgreSQL not found"
fi

# Method 3: Install PostgreSQL via Homebrew (macOS)
echo ""
echo "Method 3: Install PostgreSQL development libraries..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    if command -v brew &> /dev/null; then
        echo "Installing PostgreSQL via Homebrew..."
        brew install postgresql
        pip install psycopg2-binary --no-cache-dir --upgrade
        if [ $? -eq 0 ]; then
            echo "✅ psycopg2-binary installed successfully!"
            pip install -r requirements.txt
            deactivate
            exit 0
        fi
    else
        echo "⚠️  Homebrew not found. Install Homebrew first:"
        echo "   /bin/bash -c \"\$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\""
    fi
fi

echo ""
echo "❌ Could not install psycopg2-binary automatically"
echo ""
echo "Manual solutions:"
echo "1. Install PostgreSQL: brew install postgresql (macOS)"
echo "2. Use Python 3.11 or 3.12 instead of 3.13"
echo "3. Install from source after installing PostgreSQL dev libraries"
echo ""
echo "After installing PostgreSQL, run:"
echo "  cd backend"
echo "  source venv/bin/activate"
echo "  pip install psycopg2-binary --no-cache-dir --upgrade"
echo "  pip install -r requirements.txt"

deactivate
exit 1

