#!/bin/bash
set -e

echo "Checking database migration status..."
cd /app/models/db_schemes/minirag/

# Try to upgrade, but if it fails due to existing tables, stamp instead
if ! alembic upgrade head 2>/dev/null; then
    echo "Migration failed (likely tables already exist), stamping to head..."
    alembic stamp head
fi

cd /app

# Execute the CMD passed to the container
exec "$@"