#!/bin/bash

echo "🚀 Starting Uptime Monitor..."
echo ""
echo "📊 Dashboard: http://localhost:8000"
echo "🔐 Login: admin / admin123"
echo "🌍 Public Status: http://localhost:8000/status"
echo ""
echo "Press Ctrl+C to stop"
echo ""

cd "$(dirname "$0")"
python main.py
