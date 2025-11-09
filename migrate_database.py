#!/usr/bin/env python3
"""
Database Migration Script for BedsideBot
Adds missing columns and updates schema
"""

import sqlite3
import os
from datetime import datetime

def migrate_database():
    """Migrate database to add missing columns"""
    db_path = 'instance/bedsidebot.db'
    
    if not os.path.exists(db_path):
        print("Database file not found. Creating new database...")
        return
    
    print("Starting database migration...")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if room_number column exists in icu_sessions table
        cursor.execute("PRAGMA table_info(icu_sessions)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'room_number' not in columns:
            print("Adding room_number column to icu_sessions table...")
            cursor.execute("ALTER TABLE icu_sessions ADD COLUMN room_number TEXT")
            print("[SUCCESS] Added room_number column")
        else:
            print("[INFO] room_number column already exists")
        
        # Check if hospital_passkey column exists in hospitals table
        cursor.execute("PRAGMA table_info(hospitals)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'hospital_passkey' not in columns:
            print("Adding hospital_passkey column to hospitals table...")
            cursor.execute("ALTER TABLE hospitals ADD COLUMN hospital_passkey TEXT")
            print("[SUCCESS] Added hospital_passkey column")
        else:
            print("[INFO] hospital_passkey column already exists")
        
        # Update existing hospitals with passkeys if they don't have them
        cursor.execute("SELECT hospital_id FROM hospitals WHERE hospital_passkey IS NULL OR hospital_passkey = ''")
        hospitals_without_passkey = cursor.fetchall()
        
        for (hospital_id,) in hospitals_without_passkey:
            import random
            import string
            passkey = f"{hospital_id}{''.join(random.choices(string.digits, k=3))}"
            cursor.execute("UPDATE hospitals SET hospital_passkey = ? WHERE hospital_id = ?", (passkey, hospital_id))
            print(f"[SUCCESS] Generated passkey for hospital {hospital_id}: {passkey}")
        
        # Check and update staff table structure
        cursor.execute("PRAGMA table_info(staff)")
        staff_columns = [column[1] for column in cursor.fetchall()]
        
        missing_staff_columns = {
            'employee_id': 'TEXT',
            'experience_years': 'INTEGER',
            'start_date': 'DATE',
            'employment_status': 'TEXT',
            'access_level': 'TEXT',
            'notifications_enabled': 'BOOLEAN'
        }
        
        for col_name, col_type in missing_staff_columns.items():
            if col_name not in staff_columns:
                print(f"Adding {col_name} column to staff table...")
                cursor.execute(f"ALTER TABLE staff ADD COLUMN {col_name} {col_type}")
                print(f"[SUCCESS] Added {col_name} column")
        
        # Check and update patients table structure
        cursor.execute("PRAGMA table_info(patients)")
        patient_columns = [column[1] for column in cursor.fetchall()]
        
        missing_patient_columns = {
            'patient_name': 'TEXT',
            'age': 'INTEGER',
            'medical_condition': 'TEXT'
        }
        
        for col_name, col_type in missing_patient_columns.items():
            if col_name not in patient_columns:
                print(f"Adding {col_name} column to patients table...")
                cursor.execute(f"ALTER TABLE patients ADD COLUMN {col_name} {col_type}")
                print(f"[SUCCESS] Added {col_name} column")
        
        # Commit all changes
        conn.commit()
        print("[SUCCESS] Database migration completed successfully!")
        
        # Show current table structures
        print("\nCurrent table structures:")
        tables = ['hospitals', 'staff', 'patients', 'icu_sessions']
        for table in tables:
            cursor.execute(f"PRAGMA table_info({table})")
            columns = cursor.fetchall()
            print(f"\n{table.upper()} table columns:")
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
        
    except Exception as e:
        print(f"Migration failed: {str(e)}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    migrate_database()