# =============================================================================
# MODULE 1: DATABASE MODULE (database.py)
#
# This module handles ALL database operations.
# We use SQLite - a lightweight database that stores data in a single file.
#
# What this module does:
#   - Creates the database and tables
#   - Saves new incidents (INSERT)
#   - Retrieves incidents (SELECT)
#   - Updates incident status (UPDATE)
#   - Deletes incidents (DELETE)
#   - Calculates dashboard statistics
# =============================================================================


# ─── Import Required Libraries ──────────────────────────────────────

# sqlite3 is Python's built-in library for SQLite database
import sqlite3

# os helps us work with file paths
import os

# datetime helps us record timestamps
from datetime import datetime


# ─── Database File Path ─────────────────────────────────────────────

# This creates the path to our database file: incidents.db
# __file__ = current file (database.py)
# os.path.dirname(__file__) = models/ folder
# os.path.dirname(...) again = project root folder
# Final result: C:\...\incident_prioritization\incidents.db
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'incidents.db')


# =============================================================================
# FUNCTION: Get Database Connection
# Purpose: Opens a connection to the SQLite database
# =============================================================================
def get_db_connection():
    """
    Opens a connection to our SQLite database.
    
    row_factory = sqlite3.Row means that when we read data,
    we can access columns by name (like a dictionary).
    Example: row['title'] instead of row[1]
    """
    conn = sqlite3.connect(DB_PATH)     # Open/create the database file
    conn.row_factory = sqlite3.Row      # Allow accessing columns by name
    return conn


# =============================================================================
# FUNCTION: Initialize Database
# Purpose: Creates the database tables if they don't exist
# Called once when the application starts
# =============================================================================
def init_db():
    """
    Creates the 'incidents' table in the database.
    If the table already exists, it does nothing (CREATE TABLE IF NOT EXISTS).
    
    The table has columns for:
    1. Basic info: title, description, source, system, severity
    2. AI scores: urgency, impact, reliability, source criticality
    3. Priority: score, level, sentiment, keywords
    4. Duplicate info: is_duplicate, duplicate_of, similarity
    5. Status tracking: status, assigned_to, resolved_at
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # ── Create the main incidents table ──
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS incidents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            
            -- Basic incident information (entered by user)
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            source TEXT NOT NULL,
            system_affected TEXT NOT NULL,
            severity_input TEXT DEFAULT 'unknown',
            timestamp TEXT NOT NULL,
            created_at TEXT NOT NULL,
            
            -- AI-generated scores (computed by our AI modules)
            urgency_score REAL DEFAULT 0.0,
            business_impact REAL DEFAULT 0.0,
            reliability_score REAL DEFAULT 0.0,
            source_criticality REAL DEFAULT 0.0,
            priority_score REAL DEFAULT 0.0,
            priority_level TEXT DEFAULT 'Low',
            sentiment_score REAL DEFAULT 0.0,
            keywords TEXT DEFAULT '',
            action_recommendation TEXT DEFAULT 'Schedule Later',
            
            -- Duplicate detection results (from Module 4)
            is_duplicate INTEGER DEFAULT 0,
            duplicate_of INTEGER DEFAULT NULL,
            similarity_score REAL DEFAULT 0.0,
            
            -- Status tracking (updated by engineers)
            status TEXT DEFAULT 'Open',
            assigned_to TEXT DEFAULT '',
            resolved_at TEXT DEFAULT NULL,
            
            -- Foreign key: links duplicate_of to another incident's ID
            FOREIGN KEY (duplicate_of) REFERENCES incidents(id)
        )
    ''')

    # ── Create a logs table to track changes ──
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS incident_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            incident_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (incident_id) REFERENCES incidents(id)
        )
    ''')

    conn.commit()   # Save the changes
    conn.close()    # Close the connection


# =============================================================================
# FUNCTION: Insert (Save) New Incident
# Purpose: Saves a new incident to the database
# Returns: The ID of the newly created incident
# =============================================================================
def insert_incident(data):
    """
    Saves a new incident into the database.
    
    Parameters:
        data (dict): A dictionary containing all incident fields.
                     Example: {'title': 'Server Crash', 'description': '...', ...}
    
    Returns:
        int: The auto-generated ID of the new incident
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # Insert all the data using parameterized query (? placeholders)
    # This prevents SQL injection attacks
    cursor.execute('''
        INSERT INTO incidents (
            title, description, source, system_affected, severity_input,
            timestamp, created_at, urgency_score, business_impact,
            reliability_score, source_criticality, priority_score,
            priority_level, sentiment_score, keywords,
            action_recommendation, is_duplicate, duplicate_of, similarity_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['title'],                              # Incident title
        data['description'],                        # Incident description
        data['source'],                             # Source (server/security/payment/support)
        data['system_affected'],                    # System affected
        data.get('severity_input', 'unknown'),      # User's severity estimate
        data['timestamp'],                          # When incident happened
        datetime.now().isoformat(),                 # When record was created
        data.get('urgency_score', 0.0),             # AI urgency score
        data.get('business_impact', 0.0),           # AI business impact
        data.get('reliability_score', 0.0),         # AI reliability score
        data.get('source_criticality', 0.0),        # AI source criticality
        data.get('priority_score', 0.0),            # Final AI priority score
        data.get('priority_level', 'Low'),          # Priority level label
        data.get('sentiment_score', 0.0),           # Sentiment analysis score
        data.get('keywords', ''),                   # Extracted keywords
        data.get('action_recommendation', 'Schedule Later'),  # Recommended action
        data.get('is_duplicate', 0),                # Is it a duplicate? (0=No, 1=Yes)
        data.get('duplicate_of', None),             # ID of original incident
        data.get('similarity_score', 0.0)           # How similar to existing incidents
    ))

    incident_id = cursor.lastrowid   # Get the auto-generated ID
    conn.commit()                    # Save changes
    conn.close()                     # Close connection
    return incident_id


# =============================================================================
# FUNCTION: Get All Incidents
# Purpose: Retrieves all incidents from database, sorted by priority
# =============================================================================
def get_all_incidents(order_by='priority_score DESC'):
    """
    Gets all incidents from the database.
    
    Parameters:
        order_by (str): How to sort the results.
                        Default: 'priority_score DESC' (highest priority first)
    
    Returns:
        list: List of all incidents as Row objects
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(f'SELECT * FROM incidents ORDER BY {order_by}')
    incidents = cursor.fetchall()   # Get all matching rows
    conn.close()
    return incidents


# =============================================================================
# FUNCTION: Get Single Incident by ID
# Purpose: Gets one specific incident using its ID number
# =============================================================================
def get_incident_by_id(incident_id):
    """
    Gets one specific incident from the database.
    
    Parameters:
        incident_id (int): The ID of the incident to retrieve
    
    Returns:
        Row object or None: The incident data, or None if not found
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM incidents WHERE id = ?', (incident_id,))
    incident = cursor.fetchone()    # Get just one row
    conn.close()
    return incident


# =============================================================================
# FUNCTION: Update Incident Status
# Purpose: Changes the status and assignment of an incident
# =============================================================================
def update_incident_status(incident_id, status, assigned_to=''):
    """
    Updates an incident's status and who it's assigned to.
    
    Parameters:
        incident_id (int): The ID of the incident to update
        status (str): New status - 'Open', 'In Progress', or 'Resolved'
        assigned_to (str): Name of the engineer assigned
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    # If status is 'Resolved', record when it was resolved
    resolved_at = datetime.now().isoformat() if status == 'Resolved' else None

    cursor.execute('''
        UPDATE incidents SET status = ?, assigned_to = ?, resolved_at = ?
        WHERE id = ?
    ''', (status, assigned_to, resolved_at, incident_id))

    conn.commit()
    conn.close()


# =============================================================================
# FUNCTION: Get Incidents for Duplicate Check
# Purpose: Gets all non-duplicate incidents to compare new ones against
# =============================================================================
def get_incidents_for_duplicate_check():
    """
    Gets all incidents that are NOT duplicates.
    These are used by Module 4 (Duplicate Detector) to compare
    new incidents against existing ones.
    
    Returns:
        list: List of incident rows with id, title, description, source
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id, title, description, source FROM incidents WHERE is_duplicate = 0')
    incidents = cursor.fetchall()
    conn.close()
    return incidents


# =============================================================================
# FUNCTION: Get Dashboard Statistics
# Purpose: Calculates all the numbers shown on the dashboard
# =============================================================================
def get_dashboard_stats():
    """
    Calculates statistics for the dashboard page:
    - Total incidents count
    - Count by priority level (Critical, High, Medium, Low)
    - Count by status (Open, Resolved)
    - Number of duplicates
    - Source distribution (how many from each source)
    - Average priority score
    - 5 most recent incidents
    
    Returns:
        dict: Dictionary with all the statistics
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    stats = {}  # We'll fill this dictionary with stats

    # Count total incidents
    cursor.execute('SELECT COUNT(*) FROM incidents')
    stats['total'] = cursor.fetchone()[0]

    # Count by priority level
    cursor.execute("SELECT COUNT(*) FROM incidents WHERE priority_level = 'Critical'")
    stats['critical'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM incidents WHERE priority_level = 'High'")
    stats['high'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM incidents WHERE priority_level = 'Medium'")
    stats['medium'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM incidents WHERE priority_level = 'Low'")
    stats['low'] = cursor.fetchone()[0]

    # Count by status
    cursor.execute("SELECT COUNT(*) FROM incidents WHERE status = 'Open'")
    stats['open'] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM incidents WHERE status = 'Resolved'")
    stats['resolved'] = cursor.fetchone()[0]

    # Count duplicates
    cursor.execute("SELECT COUNT(*) FROM incidents WHERE is_duplicate = 1")
    stats['duplicates'] = cursor.fetchone()[0]

    # Source distribution - how many incidents from each source
    # Example result: {'server': 5, 'security': 3, 'payment': 2}
    cursor.execute('''
        SELECT source, COUNT(*) as count FROM incidents 
        GROUP BY source ORDER BY count DESC
    ''')
    stats['source_distribution'] = dict(cursor.fetchall())

    # Priority distribution
    cursor.execute('''
        SELECT priority_level, COUNT(*) as count FROM incidents 
        GROUP BY priority_level
    ''')
    stats['priority_distribution'] = dict(cursor.fetchall())

    # Get 5 most recent incidents
    cursor.execute('SELECT * FROM incidents ORDER BY created_at DESC LIMIT 5')
    stats['recent'] = cursor.fetchall()

    # Calculate average priority score
    cursor.execute('SELECT AVG(priority_score) FROM incidents')
    avg = cursor.fetchone()[0]
    stats['avg_priority'] = round(avg, 2) if avg else 0

    conn.close()
    return stats


# =============================================================================
# FUNCTION: Delete Incident
# Purpose: Removes one incident from the database
# =============================================================================
def delete_incident(incident_id):
    """
    Deletes an incident from the database.
    
    Parameters:
        incident_id (int): The ID of the incident to delete
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM incidents WHERE id = ?', (incident_id,))
    conn.commit()
    conn.close()


# =============================================================================
# FUNCTION: Clear All Incidents
# Purpose: Removes ALL incidents from the database (fresh start)
# =============================================================================
def clear_all_incidents():
    """
    Deletes ALL incidents from the database.
    Also resets the auto-increment counter so IDs start from 1 again.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM incidents')                          # Delete all rows
    cursor.execute('DELETE FROM sqlite_sequence WHERE name="incidents"')  # Reset ID counter
    conn.commit()
    conn.close()
