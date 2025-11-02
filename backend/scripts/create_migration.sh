#!/bin/bash
# Helper script to create Alembic migrations

if [ -z "$1" ]; then
    echo "Usage: ./create_migration.sh <migration_message>"
    exit 1
fi

alembic revision --autogenerate -m "$1"

