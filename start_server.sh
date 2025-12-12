#!/bin/bash

# Trade Management System - Quick Start Script

echo "=========================================="
echo "Trade Management System - Starting Server"
echo "=========================================="
echo ""

# Activate virtual environment
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Check if database exists
if [ ! -f "db.sqlite3" ]; then
    echo "⚠️  Database not found! Running migrations..."
    python manage.py migrate
    echo "✅ Migrations completed"
    echo ""

    echo "📊 Creating test users and sample data..."
    python manage.py create_test_users
    echo ""
fi

# Run system check
echo "🔍 Running system check..."
python manage.py check
echo ""

# Display test credentials
echo "=========================================="
echo "🔐 Test User Credentials"
echo "=========================================="
echo "Admin:     admin / admin123456"
echo "Maker 1:   maker1 / maker123456"
echo "Maker 2:   maker2 / maker123456"
echo "Checker 1: checker1 / checker123456"
echo "Checker 2: checker2 / checker123456"
echo "Viewer 1:  viewer1 / viewer123456"
echo ""
echo "📄 See TEST_USERS.md for complete details"
echo "=========================================="
echo ""

echo "🚀 Starting development server..."
echo "📱 Access the application at:"
echo "   Main App: http://localhost:8000/"
echo "   Admin:    http://localhost:8000/admin/"
echo ""
echo "Press CTRL+C to stop the server"
echo ""

# Start server
python manage.py runserver
