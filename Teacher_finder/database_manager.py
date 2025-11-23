"""
Database Manager Module
Handles all database operations for the Teacher Information System
"""
import os
import sqlite3
import hashlib
from config import DB_FILE, DEFAULT_TEACHERS, DEFAULT_ADMINS


class DatabaseManager:
    """Manages all database operations"""
    
    def __init__(self):
        """Initialize database manager and create database if needed"""
        self.db_file = DB_FILE
        self.init_database()
        print(f"[INFO] Database location: {os.path.abspath(self.db_file)}")
    
    def get_connection(self):
        """Get database connection with row factory"""
        conn = sqlite3.connect(self.db_file)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database with tables and default data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create teachers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS teachers (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                room_number TEXT NOT NULL,
                location TEXT
            )
        ''')
        
        # Create admins table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admins (
                username TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL
            )
        ''')
        
        # Insert default data if tables are empty
        self._insert_default_data(cursor)
        
        conn.commit()
        conn.close()
        print(f"[OK] Database initialized: {self.db_file}")
    
    def _insert_default_data(self, cursor):
        """Insert default teachers and admins if tables are empty"""
        # Check and insert default teachers
        cursor.execute('SELECT COUNT(*) FROM teachers')
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                'INSERT INTO teachers (id, name, department, room_number, location) VALUES (?, ?, ?, ?, ?)',
                DEFAULT_TEACHERS
            )
            print(f"[OK] Inserted {len(DEFAULT_TEACHERS)} default teachers")
        
        # Check and insert default admins
        cursor.execute('SELECT COUNT(*) FROM admins')
        if cursor.fetchone()[0] == 0:
            default_admins_hashed = [
                (username, self._hash_password(password))
                for username, password in DEFAULT_ADMINS
            ]
            cursor.executemany(
                'INSERT INTO admins (username, password_hash) VALUES (?, ?)',
                default_admins_hashed
            )
            print(f"[OK] Inserted {len(DEFAULT_ADMINS)} default admin accounts")
    
    @staticmethod
    def _hash_password(password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    # ============== ADMIN OPERATIONS ==============
    
    def verify_admin(self, username, password):
        """Verify admin credentials"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT password_hash FROM admins WHERE username = ?', (username,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return result['password_hash'] == self._hash_password(password)
        return False
    
    # ============== TEACHER OPERATIONS ==============
    
    def get_all_teachers(self):
        """Get all teachers from database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM teachers ORDER BY id')
        teachers = cursor.fetchall()
        conn.close()
        return teachers
    
    def search_teacher(self, query):
        """Search for teachers by ID or name"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Try exact ID match first
        cursor.execute('SELECT * FROM teachers WHERE id = ?', (query.upper(),))
        result = cursor.fetchone()
        
        if result:
            conn.close()
            return [result]
        
        # Search by name (partial match)
        cursor.execute('SELECT * FROM teachers WHERE name LIKE ?', (f'%{query}%',))
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_teacher_by_id(self, teacher_id):
        """Get a specific teacher by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM teachers WHERE id = ?', (teacher_id,))
        teacher = cursor.fetchone()
        conn.close()
        return teacher
    
    def add_teacher(self, teacher_id, name, department, room_number, location):
        """Add a new teacher"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO teachers (id, name, department, room_number, location) VALUES (?, ?, ?, ?, ?)',
                (teacher_id, name, department, room_number, location)
            )
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
        except Exception as e:
            print(f"[ERROR] Adding teacher: {e}")
            return False
    
    def update_teacher(self, teacher_id, name, department, room_number, location):
        """Update an existing teacher"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                'UPDATE teachers SET name = ?, department = ?, room_number = ?, location = ? WHERE id = ?',
                (name, department, room_number, location, teacher_id)
            )
            conn.commit()
            rows_affected = cursor.rowcount
            conn.close()
            return rows_affected > 0
        except Exception as e:
            print(f"[ERROR] Updating teacher: {e}")
            return False
    
    def delete_teacher(self, teacher_id):
        """Delete a teacher"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('DELETE FROM teachers WHERE id = ?', (teacher_id,))
            conn.commit()
            rows_affected = cursor.rowcount
            conn.close()
            return rows_affected > 0
        except Exception as e:
            print(f"[ERROR] Deleting teacher: {e}")
            return False
    
    def generate_teacher_id(self):
        """Generate a new unique teacher ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM teachers ORDER BY id DESC LIMIT 1')
        result = cursor.fetchone()
        conn.close()
        
        if result:
            last_id = result['id']
            # Extract number from ID (e.g., "T001" -> 1)
            num = int(last_id[1:]) + 1
            return f"T{num:03d}"
        return "T001"
    
    def check_duplicate_teacher(self, name, department, exclude_id=None):
        """Check if a teacher with the same name and department exists"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if exclude_id:
            cursor.execute(
                'SELECT id FROM teachers WHERE name = ? AND department = ? AND id != ?',
                (name, department, exclude_id)
            )
        else:
            cursor.execute(
                'SELECT id FROM teachers WHERE name = ? AND department = ?',
                (name, department)
            )
        
        result = cursor.fetchone()
        conn.close()
        return result is not None
    
    # ============== STATISTICS ==============
    
    def get_statistics(self):
        """Get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM teachers')
        teacher_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM admins')
        admin_count = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            'teacher_count': teacher_count,
            'admin_count': admin_count
        }
    
    def get_database_info(self):
        """Get detailed database information"""
        db_path = os.path.abspath(self.db_file)
        db_exists = os.path.exists(db_path)
        db_size = os.path.getsize(db_path) if db_exists else 0
        
        stats = self.get_statistics()
        
        return {
            'path': db_path,
            'exists': db_exists,
            'size_bytes': db_size,
            'size_kb': round(db_size / 1024, 2),
            'teacher_count': stats['teacher_count'],
            'admin_count': stats['admin_count']
        }
