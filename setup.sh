#!/bin/bash
# SunoZara — Complete Setup Script
# Run: bash setup.sh

echo "🌸 SunoZara Setup Starting..."

# 1. Create data directories
mkdir -p backend/data backend/uploads/audio frontend/admin
echo "✅ Directories created"

# 2. Install Python dependencies
echo "📦 Installing Python packages..."
pip install fastapi uvicorn[standard] python-multipart aiofiles google-generativeai passlib python-jose pydantic --break-system-packages -q
echo "✅ Python packages installed"

# 3. Start backend
echo "🚀 Starting FastAPI backend on port 8000..."
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
cd ..

echo ""
echo "======================================"
echo "✅ SunoZara is running!"
echo "======================================"
echo ""
echo "🌐 Frontend:  Open frontend/index.html in browser"
echo "👑 Admin:     Open frontend/admin/index.html"
echo "🔑 Password:  sunozara123"
echo "📡 Backend:   http://localhost:8000"
echo "📖 API Docs:  http://localhost:8000/docs"
echo ""
echo "To stop: kill $BACKEND_PID"
echo "======================================"
