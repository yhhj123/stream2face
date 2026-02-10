#!/bin/bash
echo "========================================"
echo "stream2face - Real-time Face Swap"
echo "========================================"
echo ""
echo "Starting application..."
echo "Web UI will be available at:"
echo "  Local: http://localhost:7861"
echo "  Share: (check terminal output)"
echo ""
echo "Press Ctrl+C to stop"
echo ""

cd "$(dirname "$0")"
source .venv/Scripts/activate
python run.py
