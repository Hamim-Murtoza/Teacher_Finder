"""
Configuration file for Teacher Information System
Centralizes all configuration settings
"""
import os

# ============== DATABASE CONFIGURATION ==============
# Database is stored in the local TeacherFinder folder
# Using the existing database file in the project directory
DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'TeacherFinder')
os.makedirs(DB_DIR, exist_ok=True)
DB_FILE = os.path.join(DB_DIR, "teacher_database.db")

# ============== UI CONFIGURATION ==============
# Color scheme
COLORS = {
    'primary': '#2c3e50',
    'secondary': '#34495e',
    'success': '#27ae60',
    'danger': '#e74c3c',
    'warning': '#f39c12',
    'info': '#3498db',
    'light': '#ecf0f1',
    'white': '#ffffff',
    'text_dark': '#2c3e50',
    'bg_light': '#f8f9fa',
    'warning_bg': '#fff3cd',
    'warning_text': '#856404'
}

# Window sizes
WINDOW_SIZES = {
    'login': '450x400',
    'main': '900x600'
}

# Fonts
FONTS = {
    'title': ('Arial', 16, 'bold'),
    'subtitle': ('Arial', 14, 'bold'),
    'heading': ('Arial', 12, 'bold'),
    'normal': ('Arial', 11),
    'normal_bold': ('Arial', 11, 'bold'),
    'button': ('Arial', 10, 'bold'),
    'button_large': ('Arial', 12, 'bold'),
    'monospace': ('Courier', 10)
}

# ============== DEFAULT DATA ==============
DEFAULT_TEACHERS = [
    ('T001', 'Dr. Rahman', 'CSE', 'A-301', 'Science Building, 3rd Floor'),
    ('T002', 'Prof. Khan', 'EEE', 'B-205', 'Engineering Building, 2nd Floor'),
    ('T003', 'Ms. Fariha', 'Physics', 'C-110', 'Arts Building, 1st Floor'),
    ('T004', 'Dr. Ahmed', 'CSE', 'A-302', 'Science Building, 3rd Floor')
]

DEFAULT_ADMINS = [
    ('admin', 'admin123'),
    ('superadmin', 'super@456')
]

# ============== APPLICATION INFO ==============
APP_NAME = "Teacher Information System"
APP_VERSION = "2.0"
