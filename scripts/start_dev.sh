#!/bin/bash
# Start development servers (backend and frontend)

set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
# Get the project root directory (parent of scripts directory)
PROJECT_ROOT="$( cd "$SCRIPT_DIR/.." && pwd )"
# Path to docker-compose file
COMPOSE_FILE="$PROJECT_ROOT/docker/docker-compose.yml"

echo "🚀 Starting NewsVoice development servers..."

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
CYAN='\033[0;36m'
NC='\033[0m'

# Initialize PID variables
BACKEND_PID=""
FRONTEND_PID=""
TAIL_BACKEND_PID=""
TAIL_FRONTEND_PID=""

# Function to cleanup background processes on exit
cleanup() {
    echo -e "\n${YELLOW}Shutting down servers...${NC}"
    [ -n "$BACKEND_PID" ] && kill $BACKEND_PID 2>/dev/null
    [ -n "$FRONTEND_PID" ] && kill $FRONTEND_PID 2>/dev/null
    [ -n "$TAIL_BACKEND_PID" ] && kill $TAIL_BACKEND_PID 2>/dev/null
    [ -n "$TAIL_FRONTEND_PID" ] && kill $TAIL_FRONTEND_PID 2>/dev/null
    exit
}

trap cleanup SIGINT SIGTERM

start_docker_services() {
    echo -e "${BLUE}Checking Docker services...${NC}"
    
    # Check if Docker is available
    if ! command -v docker &> /dev/null; then
        echo -e "${YELLOW}⚠️  Docker not found. Skipping Docker services.${NC}"
        echo -e "${YELLOW}   Make sure PostgreSQL and Redis are running manually.${NC}"
        return
    fi
    
    # Check if docker-compose file exists
    if [ ! -f "$COMPOSE_FILE" ]; then
        echo -e "${YELLOW}⚠️  Docker Compose file not found at: $COMPOSE_FILE${NC}"
        echo -e "${YELLOW}   Make sure PostgreSQL and Redis are running manually.${NC}"
        return
    fi
    
    # Use 'docker compose' (newer) or 'docker-compose' (older)
    if docker compose version &> /dev/null 2>&1; then
        COMPOSE_CMD="docker compose -f $COMPOSE_FILE"
    elif command -v docker-compose &> /dev/null; then
        COMPOSE_CMD="docker-compose -f $COMPOSE_FILE"
    else
        echo -e "${YELLOW}⚠️  Docker Compose not found. Skipping Docker services.${NC}"
        echo -e "${YELLOW}   Make sure PostgreSQL and Redis are running manually.${NC}"
        return
    fi
    
    POSTGRES_RUNNING=false
    REDIS_RUNNING=false
    
    # Check PostgreSQL
    if $COMPOSE_CMD ps postgres 2>/dev/null | grep -q "Up"; then
        POSTGRES_RUNNING=true
        echo -e "${GREEN}✓ PostgreSQL is running${NC}"
    else
        echo -e "${YELLOW}PostgreSQL is not running${NC}"
    fi
    
    # Check Redis
    if $COMPOSE_CMD ps redis 2>/dev/null | grep -q "Up"; then
        REDIS_RUNNING=true
        echo -e "${GREEN}✓ Redis is running${NC}"
    else
        echo -e "${YELLOW}Redis is not running${NC}"
    fi
    
    # Start services if needed
    if [ "$POSTGRES_RUNNING" = false ] || [ "$REDIS_RUNNING" = false ]; then
        echo -e "${YELLOW}Starting Docker services (PostgreSQL and Redis)...${NC}"
        $COMPOSE_CMD up -d postgres redis
        
        # Wait for services to be ready
        echo -e "${YELLOW}Waiting for services to be ready...${NC}"
        sleep 3
        
        # Wait for PostgreSQL to be ready
        echo -e "${YELLOW}Waiting for PostgreSQL...${NC}"
        for i in {1..30}; do
            if $COMPOSE_CMD exec -T postgres pg_isready -U newsvoice 2>/dev/null; then
                echo -e "${GREEN}✓ PostgreSQL is ready${NC}"
                break
            fi
            sleep 1
        done
        
        # Wait for Redis to be ready
        echo -e "${YELLOW}Waiting for Redis...${NC}"
        for i in {1..30}; do
            if $COMPOSE_CMD exec -T redis redis-cli ping 2>/dev/null | grep -q "PONG"; then
                echo -e "${GREEN}✓ Redis is ready${NC}"
                break
            fi
            sleep 1
        done
        
        echo -e "${GREEN}✅ Docker services are ready!${NC}"
    fi
}

# Change to project root for consistency
cd "$PROJECT_ROOT"

# Start Docker services
start_docker_services

# Start backend with logging
echo -e "${YELLOW}Starting backend server...${NC}"
cd "$PROJECT_ROOT/backend"
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Create log file for backend
BACKEND_LOG="/tmp/newsvoice_backend.log"
> "$BACKEND_LOG"  # Clear/create log file

# Start uvicorn with logging to file
uvicorn app.main:app \
    --reload \
    --host 0.0.0.0 \
    --port 8000 \
    --log-level info \
    --access-log \
    --use-colors \
    >> "$BACKEND_LOG" 2>&1 &
BACKEND_PID=$!

# Start tailing logs in background with prefix
(
    tail -f "$BACKEND_LOG" 2>/dev/null | while IFS= read -r line; do
        echo -e "${BLUE}[BACKEND]${NC} $line"
    done
) &
TAIL_BACKEND_PID=$!

# Wait a bit for backend to start
sleep 3

# Check if backend started successfully by checking if process is running and port is listening
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${RED}❌ Backend failed to start. Check logs: $BACKEND_LOG${NC}"
    exit 1
fi

# Check if backend is responding
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend server started successfully (PID: $BACKEND_PID)${NC}"
else
    echo -e "${YELLOW}⚠️  Backend is starting (PID: $BACKEND_PID)...${NC}"
fi

# Start frontend with logging
echo -e "${YELLOW}Starting frontend server...${NC}"
cd "$PROJECT_ROOT/frontend"

# Create log file for frontend
FRONTEND_LOG="/tmp/newsvoice_frontend.log"
> "$FRONTEND_LOG"  # Clear/create log file

# Start frontend with logging to file
npm run dev >> "$FRONTEND_LOG" 2>&1 &
FRONTEND_PID=$!

# Start tailing frontend logs in background with prefix
(
    tail -f "$FRONTEND_LOG" 2>/dev/null | while IFS= read -r line; do
        echo -e "${CYAN}[FRONTEND]${NC} $line"
    done
) &
TAIL_FRONTEND_PID=$!

# Wait a bit for frontend to start
sleep 3

# Check if frontend started successfully
if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo -e "${RED}❌ Frontend failed to start. Check logs: $FRONTEND_LOG${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Frontend server started (PID: $FRONTEND_PID)${NC}"

echo ""
echo -e "${GREEN}════════════════════════════════════════${NC}"
echo -e "${GREEN}✅ Development servers started!${NC}"
echo -e "${GREEN}════════════════════════════════════════${NC}"
echo -e "🔵 Backend:  http://localhost:8000"
echo -e "🟢 Frontend: http://localhost:3000"
echo -e "📄 Backend logs:  $BACKEND_LOG"
echo -e "📄 Frontend logs: $FRONTEND_LOG"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all servers${NC}"
echo ""

# Wait for processes
wait

