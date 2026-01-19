#!/bin/bash
# Build script for cloud platforms

echo "Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo "Setting up database..."
python -c "from app import app, db; app.app_context().push(); db.create_all()"

echo "Build completed successfully!"
