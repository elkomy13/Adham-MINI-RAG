#!/bin/sh
set -e

echo "=========================================="
echo "🚀 Starting Application Initialization"
echo "=========================================="

# ============================================
# STEP 1: Database Migrations (PostgreSQL)
# ============================================
echo ""
echo "📦 Step 1: Checking database migration status..."
cd /app/models/db_schemes/minirag/

# Try to upgrade, but if it fails due to existing tables, stamp instead
if ! alembic upgrade head 2>/dev/null; then
    echo "   ⚠️  Migration failed (likely tables already exist)"
    echo "   📌 Stamping database to head..."
    alembic stamp head
    echo "   ✅ Database stamped successfully"
else
    echo "   ✅ Database migrations completed successfully"
fi

cd /app

# ============================================
# STEP 2: Wait for Neo4j to be Ready
# ============================================
echo ""
echo "📊 Step 2: Waiting for Neo4j to be ready..."

python3 << 'PYTHON_SCRIPT'
import sys
import time
from pathlib import Path

# Add Src to path if needed
src_path = Path("/app/Src")
if src_path.exists():
    sys.path.insert(0, str(src_path))

try:
    from stores.graphdb.neo4j_provider import Neo4jProvider
    
    max_retries = 30
    retry_delay = 2
    
    for attempt in range(1, max_retries + 1):
        try:
            provider = Neo4jProvider()
            provider.close()
            print(f"   ✅ Neo4j is ready! (attempt {attempt})")
            sys.exit(0)
        except Exception as e:
            if attempt < max_retries:
                print(f"   ⏳ Waiting for Neo4j... (attempt {attempt}/{max_retries})")
                time.sleep(retry_delay)
            else:
                print(f"   ❌ Failed to connect to Neo4j after {max_retries} attempts")
                print(f"   Error: {e}")
                sys.exit(1)
except ImportError as e:
    print(f"   ⚠️  Could not import Neo4jProvider: {e}")
    print(f"   Skipping Neo4j check...")
    sys.exit(0)
PYTHON_SCRIPT

NEO4J_CHECK=$?
if [ $NEO4J_CHECK -ne 0 ]; then
    echo "   ⚠️  Neo4j check failed, but continuing..."
fi

# ============================================
# STEP 3: Initialize Knowledge Graph
# ============================================
echo ""
echo "🧠 Step 3: Initializing Knowledge Graph..."

# Check if setup_graph.py exists
if [ -f "/app/setup_graph.py" ]; then
    echo "   📄 Found setup_graph.py"
    
    # Run the graph setup script
    if python3 /app/setup_graph.py; then
        echo "   ✅ Knowledge graph initialized successfully"
    else
        echo "   ⚠️  Knowledge graph initialization failed"
        echo "   Continuing anyway..."
    fi
else
    echo "   ⚠️  setup_graph.py not found, skipping graph initialization"
fi

# ============================================
# STEP 4: Start Application
# ============================================
echo ""
echo "=========================================="
echo "🎯 Starting Application..."
echo "=========================================="
echo ""

# Execute the CMD passed to the container
exec "$@"