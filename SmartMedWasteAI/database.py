import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "smart_med_waste.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # 1. Users Table (Role-Based Access Control)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        role TEXT NOT NULL,
        password_hash TEXT NOT NULL,
        status TEXT NOT NULL,
        last_login TEXT NOT NULL
    )
    """)

    # 2. Waste Records Table (Core Digital Registry)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS records (
        id TEXT PRIMARY KEY,
        image_url TEXT DEFAULT '',
        predicted_category TEXT NOT NULL,
        confirmed_category TEXT NOT NULL,
        confidence REAL NOT NULL,
        department TEXT NOT NULL,
        quantity REAL NOT NULL,
        operator TEXT NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        status TEXT NOT NULL,
        human_review_required INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 3. Collections Table (Collection Tracking & Task Assignment)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS collections (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        record_id TEXT NOT NULL,
        department TEXT NOT NULL,
        category TEXT NOT NULL,
        quantity REAL NOT NULL,
        operator TEXT NOT NULL,
        deadline TEXT NOT NULL,
        pickup_time TEXT DEFAULT '—',
        completion_time TEXT DEFAULT '—',
        status TEXT NOT NULL,
        priority TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (record_id) REFERENCES records (id)
    )
    """)

    # 4. Hospital Locations & Waste Container Monitoring Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS locations (
        id TEXT PRIMARY KEY,
        department TEXT NOT NULL,
        floor_zone TEXT NOT NULL,
        container_id TEXT NOT NULL,
        capacity_threshold INTEGER NOT NULL,
        current_fill INTEGER NOT NULL
    )
    """)

    # 5. Alerts Table (Critical Events & Overdue Notifications)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alerts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT NOT NULL,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        location TEXT NOT NULL,
        severity TEXT NOT NULL,
        status TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # 6. Audit Logs Table (Regulatory Traceability & Change History)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_name TEXT NOT NULL,
        action TEXT NOT NULL,
        target_id TEXT NOT NULL,
        changes_made TEXT NOT NULL,
        result TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # Check and seed tables if empty
    cursor.execute("SELECT COUNT(*) FROM records")
    if cursor.fetchone()[0] == 0:
        seed_records = [
            ("MW-8", "", "Sharps", "White Translucent Container", 94.2, "Emergency Ward", 2.1, "Rahul Das (Operator)", "2026-10-17", "10:42 AM", "Collected", 0),
            ("MW-7", "", "Infectious Waste", "Yellow Bin", 92.6, "Intensive Care Unit (ICU)", 4.8, "Soham Roy (Operator)", "2026-10-17", "10:18 AM", "Pending", 0),
            ("MW-6", "", "Pharmaceutical Waste", "Yellow Bin", 96.0, "Central Pharmacy", 1.6, "Arjun Sen (Staff)", "2026-10-17", "09:55 AM", "Verified", 0),
            ("MW-5", "", "Recyclable Plastic", "Red Bin", 91.5, "Pathology Lab", 3.2, "Rahul Das (Operator)", "2026-10-17", "09:20 AM", "Collected", 0),
            ("MW-4", "", "General Waste", "Black Bin", 68.0, "Outpatient Clinic", 5.4, "Maya Paul (Nurse)", "2026-10-17", "08:45 AM", "Requires Review", 1),
            ("MW-3", "", "Sharps", "White Translucent Container", 95.8, "Surgery / OT", 3.5, "Rahul Das (Operator)", "2026-10-16", "04:15 PM", "Collected", 0),
            ("MW-2", "", "Infectious Waste", "Yellow Bin", 89.4, "Emergency Ward", 6.2, "Soham Roy (Operator)", "2026-10-16", "02:30 PM", "Collected", 0),
            ("MW-1", "", "Pharmaceutical Waste", "Yellow Bin", 93.1, "General Ward", 2.4, "Arjun Sen (Staff)", "2026-10-16", "11:10 AM", "Collected", 0)
        ]
        cursor.executemany("""
            INSERT INTO records (id, image_url, predicted_category, confirmed_category, confidence, department, quantity, operator, date, time, status, human_review_required)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_records)

        seed_collections = [
            ("MW-7", "Intensive Care Unit (ICU)", "Yellow Bin", 4.8, "Soham Roy", "Within 1 hr", "—", "—", "Pending", "Urgent"),
            ("MW-4", "Outpatient Clinic", "Black Bin", 5.4, "Maya Paul", "Within 2 hrs", "10:00 AM", "—", "In Transit", "Normal"),
            ("MW-8", "Emergency Ward", "White Translucent Container", 2.1, "Rahul Das", "Completed", "10:45 AM", "11:05 AM", "Collected", "Urgent"),
            ("MW-5", "Pathology Lab", "Red Bin", 3.2, "Rahul Das", "Completed", "09:30 AM", "09:48 AM", "Collected", "Normal")
        ]
        cursor.executemany("""
            INSERT INTO collections (record_id, department, category, quantity, operator, deadline, pickup_time, completion_time, status, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, seed_collections)

        seed_locations = [
            ("LOC-EMG", "Emergency Ward", "Floor 1 · Zone A", "BIN-EMG-01", 90, 75),
            ("LOC-ICU", "Intensive Care Unit (ICU)", "Floor 3 · Zone B", "BIN-ICU-02", 85, 88),
            ("LOC-LAB", "Pathology Lab", "Floor 2 · Zone C", "BIN-LAB-03", 90, 42),
            ("LOC-PHM", "Central Pharmacy", "Floor 1 · Zone D", "BIN-PHM-04", 80, 30),
            ("LOC-GEN", "General Ward", "Floor 2 · Zone A", "BIN-GEN-05", 95, 60)
        ]
        cursor.executemany("""
            INSERT INTO locations (id, department, floor_zone, container_id, capacity_threshold, current_fill)
            VALUES (?, ?, ?, ?, ?, ?)
        """, seed_locations)

        seed_alerts = [
            ("critical", "Container capacity exceeded threshold (>85%)", "ICU biohazard container is at 88% capacity. Immediate replacement required.", "Intensive Care Unit (ICU) · Floor 3", "High", "Active"),
            ("warning", "Infectious waste collection overdue", "Scheduled collection task for MW-7 has passed its priority deadline.", "Intensive Care Unit (ICU)", "Medium", "Active"),
            ("info", "Low confidence AI classification flagged", "Waste item MW-4 classified with 68% confidence (<80% threshold). Human verification required.", "Outpatient Clinic", "Low", "Active"),
            ("resolved", "Sharps container replaced and verified", "Puncture-proof container BIN-EMG-01 safely replaced with fresh container.", "Emergency Ward · Floor 1", "Low", "Resolved")
        ]
        cursor.executemany("""
            INSERT INTO alerts (type, title, description, location, severity, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, seed_alerts)

        seed_users = [
            ("Dr. Aditi Das", "admin@hospital.com", "Administrator", "sha256_demo_hash_987", "Active", "Today, 09:10 AM"),
            ("Rahul Das", "rahul.das@hospital.com", "Collection Operator", "sha256_demo_hash_654", "Active", "Today, 10:30 AM"),
            ("Soham Roy", "soham.roy@hospital.com", "Collection Operator", "sha256_demo_hash_321", "Active", "Today, 08:55 AM"),
            ("Maya Paul", "maya.paul@hospital.com", "Medical Staff / Nurse", "sha256_demo_hash_111", "Active", "Yesterday, 06:12 PM"),
            ("Arjun Sen", "arjun.sen@hospital.com", "Medical Staff / Doctor", "sha256_demo_hash_000", "Disabled", "Oct 12, 11:20 AM")
        ]
        cursor.executemany("""
            INSERT INTO users (name, email, role, password_hash, status, last_login)
            VALUES (?, ?, ?, ?, ?, ?)
        """, seed_users)

        seed_audit = [
            ("Dr. Aditi Das", "SYSTEM_INIT", "DATABASE", "Initialized 6 core regulatory tables with baseline hospital data", "Success"),
            ("Rahul Das", "RECORD_CREATED", "MW-8", "Logged Sharps (2.1 kg) with 94.2% AI confidence", "Success"),
            ("Maya Paul", "VERIFICATION_OVERRIDE", "MW-4", "AI confidence 68% flagged; staff reviewed and confirmed General Waste", "Verified"),
            ("Soham Roy", "COLLECTION_COMPLETED", "MW-8", "Collected from Emergency Ward, transferred to central disposal", "Success")
        ]
        cursor.executemany("""
            INSERT INTO audit_logs (user_name, action, target_id, changes_made, result)
            VALUES (?, ?, ?, ?, ?)
        """, seed_audit)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("SmartMedWaste AI Database initialized successfully at", DB_PATH)
