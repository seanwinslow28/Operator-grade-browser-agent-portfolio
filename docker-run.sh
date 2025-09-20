#!/bin/bash
# Docker run helper script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Default values
ACTION="help"
SCENARIO="example-form"
HEADFUL="false"
PROFILE=""

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        build)
            ACTION="build"
            shift
            ;;
        run)
            ACTION="run"
            shift
            ;;
        scenario)
            ACTION="scenario"
            SCENARIO="$2"
            shift 2
            ;;
        mcp)
            ACTION="mcp"
            shift
            ;;
        full)
            ACTION="full"
            PROFILE="--profile with-db --profile with-cache"
            shift
            ;;
        headful)
            HEADFUL="true"
            PROFILE="${PROFILE} --profile with-display"
            shift
            ;;
        clean)
            ACTION="clean"
            shift
            ;;
        *)
            echo -e "${RED}Unknown argument: $1${NC}"
            ACTION="help"
            shift
            ;;
    esac
done

# Functions
build_image() {
    echo -e "${GREEN}Building Docker image...${NC}"
    docker build -t operator-browser-agent:latest .
    echo -e "${GREEN}Build complete!${NC}"
}

run_scenario() {
    echo -e "${GREEN}Running scenario: ${SCENARIO}${NC}"

    if [ "$HEADFUL" = "true" ]; then
        echo -e "${YELLOW}Starting with display support...${NC}"
        docker-compose ${PROFILE} up -d xvfb
        sleep 5
        export DISPLAY=:99
    fi

    docker run --rm \
        -v "$(pwd)/artifacts:/app/.artifacts" \
        -v "$(pwd)/src/operator_ops/policy:/app/src/operator_ops/policy:ro" \
        -e MOCK_EVALS=1 \
        ${DISPLAY:+-e DISPLAY=$DISPLAY} \
        --network browser-net \
        operator-browser-agent:latest \
        python -m operator_ops.cli run-scenario --name "$SCENARIO" ${HEADFUL:+--headful}
}

start_mcp() {
    echo -e "${GREEN}Starting MCP server...${NC}"
    docker-compose up -d mcp-server
    echo -e "${GREEN}MCP server running on port 8765${NC}"
    echo -e "${YELLOW}Configure Claude Desktop to connect to localhost:8765${NC}"
}

start_full() {
    echo -e "${GREEN}Starting full stack with database and cache...${NC}"
    docker-compose ${PROFILE} up -d
    echo -e "${GREEN}Services started:${NC}"
    echo "  - Browser Agent"
    echo "  - MCP Server (port 8765)"
    [ -n "$PROFILE" ] && echo "  - PostgreSQL (port 5432)"
    [ -n "$PROFILE" ] && echo "  - Redis (port 6379)"
    [ "$HEADFUL" = "true" ] && echo "  - VNC Display (http://localhost:6080)"
}

clean_all() {
    echo -e "${YELLOW}Stopping all containers...${NC}"
    docker-compose down -v
    echo -e "${YELLOW}Removing artifacts...${NC}"
    rm -rf artifacts/*
    echo -e "${GREEN}Cleanup complete!${NC}"
}

show_help() {
    echo "Docker Helper for Operator Browser Agent"
    echo ""
    echo "Usage: ./docker-run.sh [command] [options]"
    echo ""
    echo "Commands:"
    echo "  build              Build Docker image"
    echo "  run                Run default scenario"
    echo "  scenario NAME      Run specific scenario"
    echo "  mcp                Start MCP server only"
    echo "  full               Start full stack (with DB & cache)"
    echo "  clean              Stop containers and clean artifacts"
    echo ""
    echo "Options:"
    echo "  headful            Run with display support (VNC)"
    echo ""
    echo "Examples:"
    echo "  ./docker-run.sh build"
    echo "  ./docker-run.sh scenario example-form"
    echo "  ./docker-run.sh scenario local-expense headful"
    echo "  ./docker-run.sh full"
    echo "  ./docker-run.sh mcp"
}

# Execute action
case $ACTION in
    build)
        build_image
        ;;
    run)
        run_scenario
        ;;
    scenario)
        run_scenario
        ;;
    mcp)
        start_mcp
        ;;
    full)
        start_full
        ;;
    clean)
        clean_all
        ;;
    *)
        show_help
        ;;
esac
