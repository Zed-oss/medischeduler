#!/usr/bin/env python
"""
Seed script to populate the database with initial data for production.
Run this after deploying to Render.
"""
import os
import sys

# Add the parent directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from seed_data import seed_database

if __name__ == '__main__':
    with app.app_context():
        print("🌱 Starting database seeding...")
        seed_database()
        print("✅ Database seeding complete!")
