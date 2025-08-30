#!/bin/bash
# Single command to run the example-form scenario and verify audit logs

set -e  # Exit on any error

cd "$(dirname "$0")"

echo "🚀 Running example-form scenario with audit verification..."
echo

# Activate virtual environment and set up environment
source .venv/bin/activate
export PYTHONPATH="${PYTHONPATH}:$(pwd)/src"
if [ -f .env ]; then
    source .env
fi

# Run the scenario and capture run directory directly
echo "📝 Starting example-form scenario..."
python -m operator_ops.cli run-scenario --name example-form

# Find the latest run directory
RUN_DIR=$(ls -t .artifacts/run-* 2>/dev/null | head -n1)

if [ -z "$RUN_DIR" ]; then
    echo "❌ Failed to find latest run directory"
    exit 1
fi

echo
echo "🔍 Verifying audit logs in: $RUN_DIR"

# Verify audit logs
if python verify_audit.py "$RUN_DIR"; then
    echo
    echo "🎉 SUCCESS: example-form scenario completed and verified!"
    echo "📁 Results available in: $RUN_DIR"
    echo "📊 Audit log: $RUN_DIR/audit.jsonl"
    echo "📷 Screenshots: $RUN_DIR/screens/"
    echo "🎬 Video: $RUN_DIR/videos/"
    
    if [ -n "$LANGFUSE_PUBLIC_KEY" ]; then
        echo "🔗 Langfuse tracing: Check your dashboard for trace events"
    fi
else
    echo
    echo "❌ FAILED: Audit log verification failed"
    exit 1
fi