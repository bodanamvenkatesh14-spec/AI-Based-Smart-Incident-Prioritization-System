# =============================================================================
# AI-BASED SMART INCIDENT PRIORITIZATION SYSTEM
# Main Application File (app.py)
#
# This is the MAIN file that runs the entire web application.
# It uses Flask (a Python web framework) to create a website
# where users can submit, view, and manage incident reports.
#
# The system has 5 AI Modules:
#   Module 1: Database (stores incidents)
#   Module 2: NLP Analyzer (reads and understands incident text)
#   Module 3: Priority Engine (calculates priority score)
#   Module 4: Duplicate Detector (finds similar/repeated incidents)
#   Module 5: Decision Support (suggests what action to take)
# =============================================================================


# ─── STEP 1: Import Required Libraries ──────────────────────────────

# Flask is a Python web framework - it helps us create websites easily
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify

# datetime helps us work with dates and times
from datetime import datetime

# json helps us work with JSON data format
import json


# ─── STEP 2: Import Our Custom AI Modules ───────────────────────────

# Module 1: Database functions - to save and retrieve incident data
from models.database import (
    init_db,                          # Creates the database tables
    insert_incident,                  # Saves a new incident
    get_all_incidents,                # Gets all incidents from database
    get_incident_by_id,               # Gets one specific incident
    update_incident_status,           # Updates incident status (Open/Resolved)
    get_incidents_for_duplicate_check,# Gets incidents for comparison
    get_dashboard_stats,              # Gets counts and statistics
    delete_incident,                  # Deletes an incident
    clear_all_incidents               # Removes all incidents
)

# Module 2: NLP Analyzer - analyzes text to understand severity
from models.nlp_analyzer import analyze_incident

# Module 3: Priority Engine - calculates the priority score
from models.priority_engine import prioritize_incident, get_priority_badge_class

# Module 4: Duplicate Detector - finds if incident already exists
from models.duplicate_detector import check_for_duplicates

# Module 5: Decision Support - suggests recommended actions
from models.decision_support import generate_full_recommendation


# ─── STEP 3: Create and Configure the Flask App ─────────────────────

# Create a Flask web application
app = Flask(__name__)

# Secret key is needed for flash messages (popup notifications)
app.secret_key = 'incident-prioritization-secret-key-2024'

# Initialize the database (create tables if they don't exist)
init_db()


# =============================================================================
# ROUTE 1: DASHBOARD (Homepage)
# URL: http://127.0.0.1:5000/
# Purpose: Shows overview of all incidents with statistics
# =============================================================================
@app.route('/')
def dashboard():
    """
    This is the HOMEPAGE of our application.
    It shows:
    - Total incidents count
    - Priority breakdown (Critical, High, Medium, Low)
    - A table of all incidents ranked by priority
    - Charts showing distribution
    """
    # Get statistics (total count, critical count, etc.)
    stats = get_dashboard_stats()

    # Get all incidents, sorted by priority score (highest first)
    incidents = get_all_incidents()

    # Show the index.html page with the data
    return render_template('index.html', stats=stats, incidents=incidents)


# =============================================================================
# ROUTE 2: SUBMIT NEW INCIDENT
# URL: http://127.0.0.1:5000/submit
# Purpose: Form to submit new incident + AI analysis pipeline
# This is where the AI magic happens!
# =============================================================================
@app.route('/submit', methods=['GET', 'POST'])
def submit_incident():
    """
    This page has TWO behaviors:
    - GET request: Shows the empty form to fill
    - POST request: Processes the submitted form data through AI pipeline
    
    The AI Pipeline has 4 steps:
    Step 1: NLP Analysis (Module 2) - reads and understands the text
    Step 2: Priority Scoring (Module 3) - calculates priority score
    Step 3: Duplicate Detection (Module 4) - checks for similar incidents
    Step 4: Decision Support (Module 5) - suggests what action to take
    """

    # If user clicked "Submit" button (POST request)
    if request.method == 'POST':

        # ── Collect form data from the HTML form ──
        title = request.form.get('title', '').strip()               # Incident title
        description = request.form.get('description', '').strip()   # Detailed description
        source = request.form.get('source', 'other')                # Where it came from
        system_affected = request.form.get('system_affected', 'other')  # Which system is affected
        severity_input = request.form.get('severity_input', 'unknown')  # User's severity estimate
        timestamp = request.form.get('timestamp', datetime.now().isoformat())  # When it happened

        # Check if required fields are filled
        if not title or not description:
            flash('Title and Description are required!', 'error')
            return render_template('submit.html')

        # ══════════════════════════════════════════════
        # AI PIPELINE START - This is the core AI logic
        # ══════════════════════════════════════════════

        # ── AI STEP 1: NLP Analysis (Module 2) ──
        # The NLP analyzer reads the title and description text
        # It extracts: keywords, sentiment, urgency score, impact score
        # Example: "server crash" → urgency = HIGH
        analysis = analyze_incident(title, description, source, system_affected, severity_input)

        # ── AI STEP 2: Priority Scoring (Module 3) ──
        # Uses the weighted formula to calculate final priority:
        # Score = (Urgency × 0.4) + (Impact × 0.3) + (Reliability × 0.2) + (Source × 0.1)
        # Then assigns level: Critical (≥0.75), High (≥0.55), Medium (≥0.35), Low (<0.35)
        analysis = prioritize_incident(analysis)

        # ── AI STEP 3: Duplicate Detection (Module 4) ──
        # Gets all existing incidents from database
        existing = get_incidents_for_duplicate_check()
        # Convert database rows to simple dictionaries
        existing_list = [{'id': e['id'], 'title': e['title'], 'description': e['description']} for e in existing]
        # Uses TF-IDF + Cosine Similarity to check if this incident is a duplicate
        dup_result = check_for_duplicates(title, description, existing_list)

        # ── AI STEP 4: Decision Support (Module 5) ──
        # Add duplicate info to the analysis results
        analysis['is_duplicate'] = dup_result['is_duplicate']       # True or False
        analysis['duplicate_of'] = dup_result['duplicate_of']       # ID of original incident
        analysis['similarity_score'] = dup_result['similarity_score']  # How similar (0.0 to 1.0)
        analysis['source'] = source

        # Generate action recommendation: "Immediate Action" / "Monitor" / "Schedule Later"
        recommendation = generate_full_recommendation(analysis)

        # ══════════════════════════════════════════════
        # AI PIPELINE END - Save results to database
        # ══════════════════════════════════════════════

        # Prepare all the data to save in database
        incident_data = {
            'title': title,
            'description': description,
            'source': source,
            'system_affected': system_affected,
            'severity_input': severity_input,
            'timestamp': timestamp,
            # These are all AI-generated scores:
            'urgency_score': analysis['urgency_score'],          # How urgent (0.0 to 1.0)
            'business_impact': analysis['business_impact'],      # Business impact (0.0 to 1.0)
            'reliability_score': analysis['reliability_score'],  # How reliable the report is
            'source_criticality': analysis['source_criticality'],# How critical the source is
            'priority_score': analysis['priority_score'],        # Final AI priority score
            'priority_level': analysis['priority_level'],        # Critical/High/Medium/Low
            'sentiment_score': analysis['sentiment_score'],      # Positive/Negative tone
            'keywords': analysis['keywords'],                    # Extracted keywords
            'action_recommendation': recommendation['action_recommendation'],  # Suggested action
            'is_duplicate': 1 if dup_result['is_duplicate'] else 0,  # 1=duplicate, 0=unique
            'duplicate_of': dup_result['duplicate_of'],          # ID of original if duplicate
            'similarity_score': dup_result['similarity_score']   # How similar to existing
        }

        # Save to database and get the new incident ID
        incident_id = insert_incident(incident_data)

        # Show success message
        flash(f'Incident #{incident_id} submitted successfully! Priority: {analysis["priority_level"]}', 'success')

        # Redirect to the detailed view of this incident
        return redirect(url_for('incident_detail', incident_id=incident_id))

    # If user just opened the page (GET request), show the empty form
    return render_template('submit.html')


# =============================================================================
# ROUTE 3: INCIDENT DETAIL PAGE
# URL: http://127.0.0.1:5000/incident/1
# Purpose: Shows detailed AI analysis of one specific incident
# =============================================================================
@app.route('/incident/<int:incident_id>')
def incident_detail(incident_id):
    """
    Shows detailed information about ONE specific incident:
    - AI priority score breakdown (urgency, impact, reliability, source)
    - Extracted keywords
    - Sentiment analysis result
    - Action recommendation (Immediate/Monitor/Schedule)
    - Suggested team assignment
    - Duplicate detection results
    """
    # Get this incident from database using its ID
    incident = get_incident_by_id(incident_id)

    # If incident doesn't exist, go back to dashboard
    if not incident:
        flash('Incident not found!', 'error')
        return redirect(url_for('dashboard'))

    # Build analysis data to generate recommendation details
    analysis = {
        'priority_score': incident['priority_score'],
        'priority_level': incident['priority_level'],
        'sentiment_score': incident['sentiment_score'],
        'is_duplicate': bool(incident['is_duplicate']),
        'keywords': incident['keywords'],
        'source': incident['source']
    }

    # Generate the full recommendation (team, response time, action items)
    recommendation = generate_full_recommendation(analysis)

    # If this is a duplicate, get the original incident details
    duplicate_incident = None
    if incident['duplicate_of']:
        duplicate_incident = get_incident_by_id(incident['duplicate_of'])

    # Show the detail page
    return render_template('incident_detail.html',
                         incident=incident,
                         recommendation=recommendation,
                         duplicate_incident=duplicate_incident,
                         badge_class=get_priority_badge_class(incident['priority_level']))


# =============================================================================
# ROUTE 4: ALL INCIDENTS (Ranked List)
# URL: http://127.0.0.1:5000/incidents
# Purpose: Shows all incidents in a filterable, ranked table
# =============================================================================
@app.route('/incidents')
def all_incidents():
    """
    Shows ALL incidents in a ranked table.
    Users can filter by:
    - Priority level (Critical/High/Medium/Low)
    - Source (Server/Security/Payment/Support)
    - Status (Open/In Progress/Resolved)
    """
    # Get filter values from URL parameters (e.g., ?priority=Critical)
    sort_by = request.args.get('sort', 'priority_score DESC')
    filter_priority = request.args.get('priority', 'all')
    filter_source = request.args.get('source', 'all')
    filter_status = request.args.get('status', 'all')

    # Get all incidents from database
    incidents = get_all_incidents(sort_by)

    # Apply filters - only keep incidents that match selected filters
    incident_list = []
    for inc in incidents:
        # Skip if priority doesn't match filter
        if filter_priority != 'all' and inc['priority_level'] != filter_priority:
            continue
        # Skip if source doesn't match filter
        if filter_source != 'all' and inc['source'] != filter_source:
            continue
        # Skip if status doesn't match filter
        if filter_status != 'all' and inc['status'] != filter_status:
            continue
        # If passed all filters, add to the list
        incident_list.append(inc)

    # Show the incidents page with filtered list
    return render_template('incidents.html',
                         incidents=incident_list,
                         current_sort=sort_by,
                         current_priority=filter_priority,
                         current_source=filter_source,
                         current_status=filter_status)


# =============================================================================
# ROUTE 5: UPDATE INCIDENT STATUS
# URL: http://127.0.0.1:5000/update_status/1 (POST request)
# Purpose: Change status of an incident (Open → In Progress → Resolved)
# =============================================================================
@app.route('/update_status/<int:incident_id>', methods=['POST'])
def update_status(incident_id):
    """
    Updates an incident's status and who it's assigned to.
    Called when user clicks "Update" on the incident detail page.
    """
    status = request.form.get('status', 'Open')        # New status
    assigned_to = request.form.get('assigned_to', '')   # Engineer name
    update_incident_status(incident_id, status, assigned_to)
    flash(f'Incident #{incident_id} status updated to {status}', 'success')
    return redirect(url_for('incident_detail', incident_id=incident_id))


# =============================================================================
# ROUTE 6: DELETE INCIDENT
# URL: http://127.0.0.1:5000/delete/1 (POST request)
# Purpose: Remove an incident from the database
# =============================================================================
@app.route('/delete/<int:incident_id>', methods=['POST'])
def delete(incident_id):
    """Deletes an incident from the database."""
    delete_incident(incident_id)
    flash(f'Incident #{incident_id} deleted successfully', 'success')
    return redirect(url_for('dashboard'))


# =============================================================================
# ROUTE 7: ANALYTICS PAGE
# URL: http://127.0.0.1:5000/analytics
# Purpose: Shows charts and statistics about all incidents
# =============================================================================
@app.route('/analytics')
def analytics():
    """
    Shows analytics page with:
    - Priority distribution bar chart
    - Source distribution chart
    - Open vs Resolved statistics
    - Top priority incidents table
    """
    stats = get_dashboard_stats()
    incidents = get_all_incidents()
    return render_template('analytics.html', stats=stats, incidents=incidents)


# =============================================================================
# ROUTE 8: API - GET ALL INCIDENTS (JSON format)
# URL: http://127.0.0.1:5000/api/incidents
# Purpose: Returns incident data in JSON format (for other applications)
# =============================================================================
@app.route('/api/incidents', methods=['GET'])
def api_get_incidents():
    """Returns all incidents as JSON data (API endpoint)."""
    incidents = get_all_incidents()
    result = []
    for inc in incidents:
        result.append(dict(inc))  # Convert database row to dictionary
    return jsonify(result)  # Send as JSON response


# =============================================================================
# ROUTE 9: API - GET STATISTICS (JSON format)
# URL: http://127.0.0.1:5000/api/stats
# Purpose: Returns dashboard statistics in JSON format
# =============================================================================
@app.route('/api/stats', methods=['GET'])
def api_get_stats():
    """Returns dashboard statistics as JSON data (API endpoint)."""
    stats = get_dashboard_stats()
    # Convert database Row objects to regular dictionaries
    stats['recent'] = [dict(r) for r in stats['recent']] if stats['recent'] else []
    return jsonify(stats)


# =============================================================================
# ROUTE 10: LOAD SAMPLE DATA
# URL: http://127.0.0.1:5000/seed (POST request)
# Purpose: Fills the database with 15 sample incidents for demo/testing
# =============================================================================
@app.route('/seed', methods=['POST'])
def seed_data():
    """
    Loads 15 sample incident reports into the database.
    Each incident goes through the full AI pipeline:
    NLP Analysis → Priority Scoring → Duplicate Detection → Decision Support
    
    This is useful for:
    - Demonstrating the system during viva
    - Testing all AI features
    - Showing the dashboard with real data
    """

    # ── 15 Sample Incidents covering different sources and severities ──
    sample_incidents = [
        {
            'title': 'Production Database Server Crash',
            'description': 'The main production database server has experienced a complete crash. All services depending on the primary DB are down. Error logs show disk I/O failure and memory corruption. Immediate data loss risk. All customers affected.',
            'source': 'server',
            'system_affected': 'database',
            'severity_input': 'critical'
        },
        {
            'title': 'Security Breach Detected on Payment Gateway',
            'description': 'Unauthorized access detected on the payment processing gateway. Multiple suspicious transactions from unknown IP addresses. Security monitoring tools flagged SQL injection attempts. Customer financial data may be compromised. Compliance violation risk.',
            'source': 'security',
            'system_affected': 'payment gateway',
            'severity_input': 'critical'
        },
        {
            'title': 'API Response Time Degradation',
            'description': 'REST API response times have increased from 200ms to 3500ms average. High CPU usage detected on API servers. Users reporting slow page loads and timeout errors. The issue started after the latest deployment.',
            'source': 'server',
            'system_affected': 'api',
            'severity_input': 'high'
        },
        {
            'title': 'Customer Complaint - Unable to Process Payment',
            'description': 'Multiple customers reporting inability to complete payment transactions. Error message shows transaction timeout. Support tickets have increased by 300% in the last hour. Revenue impact estimated at $50,000 per hour.',
            'source': 'support',
            'system_affected': 'payment gateway',
            'severity_input': 'high'
        },
        {
            'title': 'DDoS Attack on Web Application Firewall',
            'description': 'Distributed denial of service attack detected targeting the main web application. Traffic spike of 10x normal levels. WAF is struggling to filter malicious requests. Some legitimate users experiencing service unavailable errors.',
            'source': 'security',
            'system_affected': 'firewall',
            'severity_input': 'critical'
        },
        {
            'title': 'Memory Leak in Authentication Service',
            'description': 'Authentication service showing gradual memory leak. Memory usage has grown from 2GB to 12GB over the past 6 hours. Login success rate has dropped to 85%. Server restart required soon to prevent complete failure.',
            'source': 'server',
            'system_affected': 'authentication',
            'severity_input': 'high'
        },
        {
            'title': 'Email Notification Service Delay',
            'description': 'Email notification service experiencing delays of 30-60 minutes. Queue backlog has grown to 50,000 pending emails. Not critical but affecting user experience. Some password reset emails are delayed.',
            'source': 'application',
            'system_affected': 'email',
            'severity_input': 'medium'
        },
        {
            'title': 'CDN Cache Invalidation Issue',
            'description': 'Content Delivery Network cache invalidation is not working correctly. Some users seeing stale content. The issue is intermittent and affects approximately 10% of requests. No data integrity concerns.',
            'source': 'network',
            'system_affected': 'cdn',
            'severity_input': 'medium'
        },
        {
            'title': 'Scheduled Maintenance - Backup System Upgrade',
            'description': 'Planned maintenance window for backup system upgrade. The backup service will be offline for approximately 2 hours. All other systems will continue to operate normally. Scheduled for off-peak hours.',
            'source': 'server',
            'system_affected': 'backup',
            'severity_input': 'low'
        },
        {
            'title': 'Minor UI Bug in Admin Dashboard',
            'description': 'A cosmetic bug in the admin dashboard where the sidebar menu does not collapse properly on mobile devices. No functional impact. Enhancement request from the internal team. Low priority fix.',
            'source': 'support',
            'system_affected': 'application',
            'severity_input': 'low'
        },
        {
            'title': 'Load Balancer Health Check Failure',
            'description': 'One of the load balancer nodes is failing health checks intermittently. Traffic is being rerouted to the remaining healthy nodes. No service degradation observed yet but risk of overload if another node fails.',
            'source': 'network',
            'system_affected': 'load balancer',
            'severity_input': 'high'
        },
        {
            'title': 'DNS Resolution Intermittent Failures',
            'description': 'DNS resolution is failing intermittently for some subdomains. Approximately 5% of DNS queries are timing out. Users in specific geographic regions reporting inability to access the service. CDN edge nodes affected.',
            'source': 'network',
            'system_affected': 'dns',
            'severity_input': 'high'
        },
        {
            'title': 'Database Server Unresponsive - Production',
            'description': 'Production database server has become unresponsive. All queries are timing out. The server shows complete failure with disk I/O errors. This is causing a crash across all dependent microservices. Data loss possible.',
            'source': 'server',
            'system_affected': 'database',
            'severity_input': 'critical'
        },
        {
            'title': 'Monitoring Dashboard Update Request',
            'description': 'Request to update the monitoring dashboard to include new metrics for the recently deployed microservices. This is an enhancement request, not urgent. Can be scheduled during the next sprint.',
            'source': 'support',
            'system_affected': 'monitoring',
            'severity_input': 'low'
        },
        {
            'title': 'Payment Transaction Failures - Gateway Timeout',
            'description': 'Payment gateway returning timeout errors for 40% of transactions. Revenue loss estimated growing. Multiple customer complaints received. The payment processor API is experiencing high latency. Transaction errors increasing.',
            'source': 'payment',
            'system_affected': 'payment gateway',
            'severity_input': 'critical'
        }
    ]

    # ── Process each sample incident through the AI Pipeline ──
    for inc in sample_incidents:
        timestamp = datetime.now().isoformat()  # Current time

        # STEP 1: NLP Analysis - analyze the text
        analysis = analyze_incident(
            inc['title'], inc['description'],
            inc['source'], inc['system_affected'],
            inc['severity_input']
        )

        # STEP 2: Priority Scoring - calculate priority
        analysis = prioritize_incident(analysis)

        # STEP 3: Duplicate Detection - check for duplicates
        existing = get_incidents_for_duplicate_check()
        existing_list = [{'id': e['id'], 'title': e['title'], 'description': e['description']} for e in existing]
        dup_result = check_for_duplicates(inc['title'], inc['description'], existing_list)

        # STEP 4: Decision Support - generate recommendation
        analysis['is_duplicate'] = dup_result['is_duplicate']
        analysis['duplicate_of'] = dup_result['duplicate_of']
        analysis['similarity_score'] = dup_result['similarity_score']
        analysis['source'] = inc['source']
        recommendation = generate_full_recommendation(analysis)

        # Save to database
        data = {
            'title': inc['title'],
            'description': inc['description'],
            'source': inc['source'],
            'system_affected': inc['system_affected'],
            'severity_input': inc['severity_input'],
            'timestamp': timestamp,
            'urgency_score': analysis['urgency_score'],
            'business_impact': analysis['business_impact'],
            'reliability_score': analysis['reliability_score'],
            'source_criticality': analysis['source_criticality'],
            'priority_score': analysis['priority_score'],
            'priority_level': analysis['priority_level'],
            'sentiment_score': analysis['sentiment_score'],
            'keywords': analysis['keywords'],
            'action_recommendation': recommendation['action_recommendation'],
            'is_duplicate': 1 if dup_result['is_duplicate'] else 0,
            'duplicate_of': dup_result['duplicate_of'],
            'similarity_score': dup_result['similarity_score']
        }
        insert_incident(data)

    # Show success message
    flash(f'Successfully loaded {len(sample_incidents)} sample incidents!', 'success')
    return redirect(url_for('dashboard'))


# =============================================================================
# ROUTE 11: CLEAR ALL DATA
# URL: http://127.0.0.1:5000/clear (POST request)
# Purpose: Removes all incidents from database (for fresh start)
# =============================================================================
@app.route('/clear', methods=['POST'])
def clear_data():
    """Removes all incident data from the database."""
    clear_all_incidents()
    flash('All incident data has been cleared!', 'success')
    return redirect(url_for('dashboard'))


# =============================================================================
# TEMPLATE FILTER: Priority Badge
# Purpose: Helps HTML templates show correct CSS class for priority badges
# =============================================================================
@app.template_filter('priority_badge')
def priority_badge_filter(level):
    """
    Jinja2 template filter.
    Converts priority level to CSS class name.
    Example: 'Critical' → 'badge-critical'
    """
    return get_priority_badge_class(level)


# =============================================================================
# MAIN ENTRY POINT
# This runs when you execute: python app.py
# =============================================================================
if __name__ == '__main__':
    print("=" * 60)
    print("  AI-Based Smart Incident Prioritization System")
    print("  Starting on http://127.0.0.1:5000")
    print("=" * 60)
    # Start the web server
    # debug=True means it auto-reloads when you change code
    # host='127.0.0.1' means it runs on your local computer
    # port=5000 means the website is at localhost:5000
    app.run(debug=True, host='127.0.0.1', port=5000)
