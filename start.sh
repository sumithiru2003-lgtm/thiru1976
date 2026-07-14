#!/bin/bash
# start.sh — Start the Cleveland-Cliffs Order Hold Enrichment Application
# This script checks prerequisites, finds available ports, installs dependencies,
# initializes the database, seeds users, starts backend and frontend services.

set -e
trap 'echo "Shutting down..."; [ -f .pids ] && while IFS= read -r pid; do kill "$pid" 2>/dev/null || true; done < .pids; rm -f .pids; exit 0' SIGINT SIGTERM

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR"
cd "$PROJECT_ROOT"

# Portable sed (macOS + Linux)
portable_sed() {
    if [[ "$OSTYPE" == "darwin"* ]]; then
        sed -i '' "$@"
    else
        sed -i "$@"
    fi
}

# Port detection
find_available_port() {
    local port=$1
    while lsof -iTCP:$port -sTCP:LISTEN -t >/dev/null 2>&1; do
        echo "Port $port in use, trying $((port+1))..." >&2
        port=$((port+1))
    done
    echo $port
}

# === Prerequisite checks ===
check_prerequisites() {
    local errors=0
    echo "=== Checking prerequisites ==="

    # Python 3.10+
    if command -v python3 &>/dev/null; then
        PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
        PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
        if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 10 ]); then
            echo "❌ Python 3.10+ required (found $PYTHON_VERSION)"
            errors=$((errors+1))
        else
            echo "✓ Python $PYTHON_VERSION"
        fi
    else
        echo "❌ Python 3 not found. Install from https://python.org"
        errors=$((errors+1))
    fi

    # Node.js 18+
    if command -v node &>/dev/null; then
        NODE_VERSION=$(node --version | sed 's/v//')
        NODE_MAJOR=$(echo $NODE_VERSION | cut -d. -f1)
        if [ "$NODE_MAJOR" -lt 18 ]; then
            echo "❌ Node.js 18+ required (found $NODE_VERSION)"
            errors=$((errors+1))
        else
            echo "✓ Node.js $NODE_VERSION"
        fi
    else
        echo "❌ Node.js not found. Install from https://nodejs.org"
        errors=$((errors+1))
    fi

    # npm
    if ! command -v npm &>/dev/null; then
        echo "❌ npm not found"
        errors=$((errors+1))
    else
        echo "✓ npm $(npm --version)"
    fi

    # pip
    if command -v python3 &>/dev/null && ! python3 -m pip --version &>/dev/null; then
        echo "❌ pip not found. Run: python3 -m ensurepip"
        errors=$((errors+1))
    fi

    if [ $errors -gt 0 ]; then
        echo ""
        echo "❌ $errors prerequisite(s) missing. Please install them and retry."
        exit 1
    fi
    echo ""
}

check_prerequisites

# === Find available ports ===
echo "=== Detecting available ports ==="
BACKEND_PORT=$(find_available_port 9000)
FRONTEND_PORT=$(find_available_port 5173)
echo "  Backend port:  $BACKEND_PORT"
echo "  Frontend port: $FRONTEND_PORT"
echo ""

# === Update configuration files with detected ports ===
echo "=== Updating configuration files ==="

# Update shared_config.json ports using Python (portable)
if [ -f "shared_config.json" ]; then
    if python3 -c "
import json, sys
with open('shared_config.json') as f: cfg = json.load(f)
cfg.setdefault('api', {})
cfg['api']['backend_port'] = int(sys.argv[1])
cfg['api']['frontend_port'] = int(sys.argv[2])
with open('shared_config.json', 'w') as f: json.dump(cfg, f, indent=2)
" "$BACKEND_PORT" "$FRONTEND_PORT"; then
        echo "  Updated shared_config.json"
    else
        echo "  WARNING: Failed to update shared_config.json, frontend may use default ports"
    fi
fi

# Update frontend .env file with backend port
if [ -d "frontend" ]; then
    if [ ! -f "frontend/.env" ]; then
        echo "VITE_API_URL=http://localhost:$BACKEND_PORT" > frontend/.env
        echo "  Created frontend/.env"
    else
        portable_sed "s|VITE_API_URL=.*|VITE_API_URL=http://localhost:$BACKEND_PORT|" frontend/.env
        echo "  Updated frontend/.env"
    fi
fi

# Set environment variables for backend
export DATABASE_URL="${DATABASE_URL:-sqlite:///./workspace/app.db}"
export JWT_SECRET="${JWT_SECRET:-dev-secret-please-change-in-production-minimum-32-chars}"
export BACKEND_PORT="$BACKEND_PORT"
export FRONTEND_PORT="$FRONTEND_PORT"
export CORS_ORIGINS="http://localhost:$FRONTEND_PORT"
export LOG_LEVEL="${LOG_LEVEL:-INFO}"
export RETENTION_DAYS="${RETENTION_DAYS:-90}"
echo ""

# === Backend setup ===
echo "=== Setting up backend ==="
BACKEND_DIR="$PROJECT_ROOT"

# Create workspace directories if they don't exist
mkdir -p workspace/inbound workspace/staging workspace/outbound
echo "  Workspace directories created"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "  Creating Python virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate
echo "  Virtual environment activated"

# Install backend dependencies
echo "  Installing backend dependencies..."
if [ -f "pyproject.toml" ]; then
    pip install . -q
else
    echo "  ❌ pyproject.toml not found"
    exit 1
fi
echo "  Backend dependencies installed"

# Initialize database and run seed data
echo "  Initializing database and seeding users..."
python3 -m app.seed 2>/dev/null || {
    echo "  ⚠ Seed script completed with warnings (database may already be seeded)"
}
echo ""

# Start backend
echo "=== Starting backend ==="
echo "  Backend API starting on http://localhost:$BACKEND_PORT"
uvicorn app.main:app --host 0.0.0.0 --port $BACKEND_PORT >/dev/null 2>&1 &
BACKEND_PID=$!
echo "$BACKEND_PID" > .pids
echo "  Backend PID: $BACKEND_PID"

# Wait for backend to be ready
sleep 3
if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
    echo "  ❌ Backend failed to start"
    exit 1
fi
echo ""

# === Frontend setup ===
if [ -d "frontend" ] && [ -f "frontend/package.json" ]; then
    echo "=== Setting up frontend ==="
    cd frontend
    
    # Install frontend dependencies
    echo "  Installing frontend dependencies..."
    npm install -q
    echo "  Frontend dependencies installed"
    
    # Start frontend
    echo ""
    echo "=== Starting frontend ==="
    echo "  Frontend starting on http://localhost:$FRONTEND_PORT"
    npm run dev -- --port $FRONTEND_PORT --host >/dev/null 2>&1 &
    FE_PID=$!
    echo "$FE_PID" >> "$PROJECT_ROOT/.pids"
    echo "  Frontend PID: $FE_PID"
    
    cd "$PROJECT_ROOT"
    
    # Wait for frontend to be ready
    sleep 2
    if ! kill -0 "$FE_PID" 2>/dev/null; then
        echo "  ⚠ Frontend process may have exited (check logs)"
    fi
fi

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "  Cleveland-Cliffs Order Hold Enrichment MVP"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "=== Services Running ==="
echo "  Backend API:  http://localhost:$BACKEND_PORT"
echo "  API Docs:     http://localhost:$BACKEND_PORT/api/v1"
if [ -d "frontend" ] && [ -f "frontend/package.json" ]; then
    echo "  Frontend UI:  http://localhost:$FRONTEND_PORT"
    echo "  Login Page:   http://localhost:$FRONTEND_PORT/login"
    echo "  Dashboard:    http://localhost:$FRONTEND_PORT/dashboard"
fi
echo ""
echo "=== Default Credentials ==="
echo "  Admin:         admin@example.com / admin123"
echo "  Operator:      operator@example.com / operator123"
echo "  Data Steward:  steward@example.com / steward123"
echo "  Audit Rev.:    auditor@example.com / auditor123"
echo "  Support:       support@example.com / support123"
echo ""
echo "=== Database ==="
echo "  Location: $DATABASE_URL"
echo ""
echo "Press Ctrl+C to stop all services, or run ./stop.sh"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Wait for processes
wait
