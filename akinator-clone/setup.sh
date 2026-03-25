#!/bin/bash

# Quick start script for local development

set -e

echo "🎮 Akinator Clone - Local Setup"
echo "==============================="

# Backend setup
echo ""
echo "📦 Setting up backend..."
cd apps/api

if [ ! -d "venv" ]; then
    echo "  Creating virtual environment..."
    python -m venv venv
fi

echo "  Activating virtual environment..."
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null || true

echo "  Installing dependencies..."
pip install -q -r requirements.txt

echo "  Seeding database..."
python -m app.jobs.seed_data

cd -

# Frontend setup
echo ""
echo "🎨 Setting up frontend..."
cd apps/web

if [ ! -d "node_modules" ]; then
    echo "  Installing dependencies..."
    npm install -q
fi

cd -

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "  1. Start backend:  cd apps/api && python -m uvicorn app.main:app --reload"
echo "  2. Start frontend: cd apps/web && npm run dev"
echo ""
echo "🎮 Open http://localhost:3000 in your browser"
