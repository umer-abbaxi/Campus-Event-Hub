import os
import sqlite3
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FOLDER = os.path.join(BASE_DIR, 'database')
os.makedirs(DB_FOLDER, exist_ok=True)
DB_PATH = os.path.join(DB_FOLDER, 'events.db')

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

def add_column_if_not_exists(table_name: str, column_def: str):
    col_name = column_def.split()[0].strip()
    cursor.execute(f"PRAGMA table_info({table_name})")
    existing = [row[1] for row in cursor.fetchall()]
    if col_name not in existing:
        cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_def}")

# --- Existing tables (unchanged) ---
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL,
    security_key TEXT NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS society_info (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL, 
    display_name TEXT NOT NULL,    
    advisor_name TEXT,
    judges_list TEXT,              
    cabinet_limit INTEGER DEFAULT 30,
    team_limit INTEGER DEFAULT 30, 
    legal_status TEXT DEFAULT 'Good', 
    admin_notes TEXT               
);
""")

# Society profile extra columns (already added earlier)
add_column_if_not_exists("society_info", "logo_path TEXT")
add_column_if_not_exists("society_info", "description TEXT")
add_column_if_not_exists("society_info", "social_links TEXT")
add_column_if_not_exists("society_info", "contact_email TEXT")
add_column_if_not_exists("society_info", "office_location TEXT")

cursor.execute("""
CREATE TABLE IF NOT EXISTS competition_teams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    society_username TEXT NOT NULL,
    team_name TEXT NOT NULL,
    member_names TEXT NOT NULL, 
    idea_pitch TEXT,
    score INTEGER DEFAULT 0,
    is_winner BOOLEAN DEFAULT 0
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    society TEXT NOT NULL,
    location TEXT NOT NULL,
    date TEXT NOT NULL,
    description TEXT,
    event_type TEXT,
    budget_request REAL,
    expected_audience INTEGER,
    resources_needed TEXT,
    status TEXT DEFAULT 'Pending',
    risk_level TEXT DEFAULT 'Low',
    resources_allocated TEXT,
    admin_feedback TEXT,
    ticket_price REAL DEFAULT 0,
    revenue_collected REAL DEFAULT 0
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS cabinet_positions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    society_username TEXT NOT NULL,
    title TEXT NOT NULL,
    seats INTEGER NOT NULL,
    status TEXT DEFAULT 'Open'
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    position_id INTEGER NOT NULL,
    student_username TEXT NOT NULL,
    full_name TEXT NOT NULL,
    skills TEXT NOT NULL,
    experience TEXT,
    education TEXT,
    status TEXT DEFAULT 'Applied',
    interview_date TEXT,
    interview_location TEXT,
    interview_feedback TEXT,
    FOREIGN KEY(position_id) REFERENCES cabinet_positions(id)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    student_username TEXT NOT NULL,
    ticket_type TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    total_price REAL NOT NULL,
    unique_code TEXT NOT NULL,
    purchase_date TEXT NOT NULL,
    FOREIGN KEY(event_id) REFERENCES events(id)
);
""")

# --- Identity tables (already added earlier) ---
cursor.execute("""
CREATE TABLE IF NOT EXISTS student_profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    full_name TEXT,
    email TEXT,
    roll_number TEXT,
    department TEXT,
    batch TEXT,
    phone TEXT,
    FOREIGN KEY(username) REFERENCES users(username)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS advisor_approvals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    society_username TEXT UNIQUE NOT NULL,
    advisor_username TEXT,
    status TEXT DEFAULT 'Not Requested',
    requested_at TEXT,
    decided_at TEXT,
    advisor_notes TEXT,
    FOREIGN KEY(society_username) REFERENCES users(username),
    FOREIGN KEY(advisor_username) REFERENCES users(username)
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS admin_staff_permissions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    can_approve_events INTEGER DEFAULT 0,
    can_manage_societies INTEGER DEFAULT 0,
    can_view_reports INTEGER DEFAULT 0,
    FOREIGN KEY(username) REFERENCES users(username)
);
""")

# ============================================================
# NEW FEATURES: Event lifecycle, visibility, scheduling, venues,
# tags/categories, media, capacity, RSVP, waitlist, featured, ICS
# ============================================================

# Add new columns to existing events table (additive, old fields remain)
add_column_if_not_exists("events", "start_at TEXT")  # ISO: YYYY-MM-DD HH:MM
add_column_if_not_exists("events", "end_at TEXT")
add_column_if_not_exists("events", "timezone TEXT")  # e.g. Asia/Karachi

add_column_if_not_exists("events", "capacity INTEGER")
add_column_if_not_exists("events", "seats_sold INTEGER DEFAULT 0")  # for paid tickets
add_column_if_not_exists("events", "rsvp_count INTEGER DEFAULT 0")  # for RSVP mode

add_column_if_not_exists("events", "registration_mode TEXT DEFAULT 'Paid'")  # Paid or RSVP
add_column_if_not_exists("events", "publish_status TEXT DEFAULT 'Draft'")    # Draft/Published/Unpublished
add_column_if_not_exists("events", "publish_at TEXT")                        # schedule publish time
add_column_if_not_exists("events", "unpublish_at TEXT")                      # schedule unpublish time

add_column_if_not_exists("events", "visibility TEXT DEFAULT 'Public'")       # Public/Private/Department/Year
add_column_if_not_exists("events", "allowed_department TEXT")
add_column_if_not_exists("events", "allowed_year TEXT")

add_column_if_not_exists("events", "is_featured INTEGER DEFAULT 0")
add_column_if_not_exists("events", "featured_rank INTEGER DEFAULT 0")

add_column_if_not_exists("events", "venue_id INTEGER")
add_column_if_not_exists("events", "poster_path TEXT")
add_column_if_not_exists("events", "banner_path TEXT")

# Categories table + mapping
cursor.execute("""
CREATE TABLE IF NOT EXISTS event_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS event_category_map (
    event_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    PRIMARY KEY(event_id, category_id),
    FOREIGN KEY(event_id) REFERENCES events(id),
    FOREIGN KEY(category_id) REFERENCES event_categories(id)
);
""")

# Tags table + mapping
cursor.execute("""
CREATE TABLE IF NOT EXISTS event_tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL
);
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS event_tag_map (
    event_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    PRIMARY KEY(event_id, tag_id),
    FOREIGN KEY(event_id) REFERENCES events(id),
    FOREIGN KEY(tag_id) REFERENCES event_tags(id)
);
""")

# Gallery images per event
cursor.execute("""
CREATE TABLE IF NOT EXISTS event_gallery (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    image_path TEXT NOT NULL,
    uploaded_at TEXT,
    FOREIGN KEY(event_id) REFERENCES events(id)
);
""")

# RSVP registrations (free)
cursor.execute("""
CREATE TABLE IF NOT EXISTS rsvps (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    student_username TEXT NOT NULL,
    status TEXT DEFAULT 'Registered', -- Registered/Cancelled
    created_at TEXT NOT NULL,
    UNIQUE(event_id, student_username),
    FOREIGN KEY(event_id) REFERENCES events(id)
);
""")

# Waitlist for both paid and RSVP when full
cursor.execute("""
CREATE TABLE IF NOT EXISTS waitlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    student_username TEXT NOT NULL,
    status TEXT DEFAULT 'Waiting', -- Waiting/Promoted/Cancelled
    created_at TEXT NOT NULL,
    promoted_at TEXT,
    UNIQUE(event_id, student_username),
    FOREIGN KEY(event_id) REFERENCES events(id)
);
""")

# Venues and conflict checking
cursor.execute("""
CREATE TABLE IF NOT EXISTS venues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    location TEXT,
    capacity INTEGER,
    notes TEXT
);
""")

# Optional: seed a few venues (safe insert)
def insert_venue(name, location=None, capacity=None):
    try:
        cursor.execute("INSERT INTO venues (name, location, capacity) VALUES (?, ?, ?)",
                       (name, location, capacity))
    except sqlite3.IntegrityError:
        pass

insert_venue("Main Auditorium", "Block A", 500)
insert_venue("Seminar Hall 1", "Block B", 120)
insert_venue("Open Ground", "Sports Area", 1000)

# --- Seed Data (existing) ---
def insert_user(username, password, role, key):
    try:
        hashed = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (username, password, role, security_key) VALUES (?, ?, ?, ?)",
            (username, hashed, role, key)
        )
    except sqlite3.IntegrityError:
        pass

def insert_society_info(username, display_name):
    try:
        cursor.execute(
            "INSERT INTO society_info (username, display_name) VALUES (?, ?)",
            (username, display_name)
        )
    except sqlite3.IntegrityError:
        pass

def insert_student_profile(username):
    try:
        cursor.execute("INSERT INTO student_profiles (username) VALUES (?)", (username,))
    except sqlite3.IntegrityError:
        pass

def insert_advisor_approval_row(society_username):
    try:
        cursor.execute(
            "INSERT INTO advisor_approvals (society_username, status) VALUES (?, ?)",
            (society_username, "Not Requested")
        )
    except sqlite3.IntegrityError:
        pass

insert_user('admin', 'admin123', 'admin', 'secret')
insert_user('student1', 'student123', 'student', 'secret')
insert_student_profile('student1')

societies = [
    ("society1", "General Society Head"),
    ("hult_prize", "Hult Prize Society"),
    ("ai_society", "Artificial Intelligence Society"),
    ("cultural_soc", "Cultural Society"),
    ("sports_club", "Sports Club"),
    ("business_club", "Business Club"),
    ("arts_drama", "Arts & Drama Society"),
    ("music_soc", "Music Society"),
    ("debate_club", "Debate & Declamation Club"),
    ("media_club", "Media & Photography Club"),
    ("ieee_branch", "IEEE Student Branch"),
    ("gdsc", "Google DSC"),
    ("adventure_club", "Adventure & Hiking Club"),
    ("literature_soc", "Literature Society"),
    ("gaming_guild", "Gaming Guild"),
    ("social_work", "Social Welfare Society")
]

for user, name in societies:
    password = 'society123' if user == 'society1' else '123'
    insert_user(user, password, 'society_head', 'secret')
    insert_society_info(user, name)
    insert_advisor_approval_row(user)

conn.commit()
conn.close()
print("Database initialized with Ticketing System + Full Event Lifecycle Features.")