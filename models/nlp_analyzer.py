# =============================================================================
# MODULE 2: NLP-BASED INCIDENT ANALYZER (nlp_analyzer.py)
#
# NLP = Natural Language Processing
# This module READS and UNDERSTANDS incident text using AI techniques.
#
# What this module does:
#   1. Text Preprocessing - cleans the text (removes symbols, lowercase)
#   2. Keyword Extraction - finds important words like "crash", "breach"
#   3. Sentiment Analysis - detects urgency tone (negative = more urgent)
#   4. Urgency Score - how urgent is this incident? (0.0 to 1.0)
#   5. Business Impact Score - how much does it affect business? (0.0 to 1.0)
#   6. Reliability Score - how trustworthy is this report? (0.0 to 1.0)
#   7. Source Criticality - how critical is the source? (0.0 to 1.0)
#
# AI Techniques Used:
#   ✔ Keyword-based text classification
#   ✔ Sentiment analysis (positive/negative tone detection)
#   ✔ Feature extraction from text
#   ✔ Weighted scoring system
# =============================================================================


# ─── Import Required Libraries ──────────────────────────────────────

# re = Regular Expressions, used for text pattern matching
import re

# math = mathematical operations
import math

# Counter = helps count word occurrences
from collections import Counter


# =============================================================================
# KEYWORD DICTIONARIES
# These dictionaries contain keywords and their weights (0.0 to 1.0).
# When we find these keywords in incident text, it tells us the severity.
#
# Higher weight = more severe/urgent
# =============================================================================

# ── CRITICAL Keywords (weight 0.85 to 1.0) ──
# These words indicate the MOST serious incidents
CRITICAL_KEYWORDS = {
    'crash': 1.0,               # System crashed completely
    'down': 0.95,               # System is down
    'outage': 1.0,              # Service outage
    'failure': 0.9,             # System failure
    'security breach': 1.0,     # Security was breached
    'data loss': 1.0,           # Data was lost
    'compromised': 0.95,        # System was compromised
    'unresponsive': 0.85,       # System not responding
    'critical': 0.9,            # Marked as critical
    'emergency': 1.0,           # Emergency situation
    'exploit': 0.95,            # Security exploit found
    'ransomware': 1.0,          # Ransomware attack
    'ddos': 0.95,               # DDoS attack
    'injection': 0.9,           # SQL injection attack
    'unauthorized': 0.85,       # Unauthorized access
    'breach': 0.95,             # Any kind of breach
    'corruption': 0.9,          # Data corruption
    'fatal': 0.95,              # Fatal error
    'catastrophic': 1.0,        # Catastrophic failure
    'production down': 1.0,     # Production server down
    'service unavailable': 0.9, # Service not available
    'complete failure': 1.0,    # Complete system failure
    'system crash': 1.0         # System crashed
}

# ── HIGH Keywords (weight 0.5 to 0.8) ──
# These words indicate serious but not catastrophic issues
HIGH_KEYWORDS = {
    'error': 0.7,                   # General error
    'degraded': 0.75,               # Performance degraded
    'slow': 0.6,                    # System running slow
    'timeout': 0.7,                 # Requests timing out
    'warning': 0.5,                 # Warning issued
    'high cpu': 0.7,                # CPU usage too high
    'memory leak': 0.8,             # Memory leak detected
    'disk full': 0.75,              # Disk space full
    'connection lost': 0.7,         # Lost connection
    'failed': 0.7,                  # Operation failed
    'malfunction': 0.75,            # System malfunction
    'unstable': 0.7,                # System unstable
    'overloaded': 0.75,             # System overloaded
    'authentication failure': 0.7,  # Login failed
    'payment failed': 0.8,          # Payment didn't process
    'transaction error': 0.75,      # Transaction error
    'database error': 0.8,          # Database problem
    'network issue': 0.65,          # Network problem
    'api error': 0.7,               # API error
    'server error': 0.75            # Server error
}

# ── MEDIUM Keywords (weight 0.3 to 0.5) ──
# These words indicate moderate issues
MEDIUM_KEYWORDS = {
    'intermittent': 0.5,    # Happens sometimes
    'occasional': 0.4,     # Happens occasionally
    'minor': 0.3,          # Minor issue
    'delay': 0.45,         # Delayed response
    'slow response': 0.5,  # Slow but working
    'retry': 0.4,          # Needs retry
    'fluctuating': 0.45,   # Performance fluctuates
    'periodic': 0.4,       # Happens periodically
    'inconsistent': 0.5,   # Inconsistent behavior
    'lag': 0.45,           # System lagging
    'bottleneck': 0.5,     # Performance bottleneck
    'queue': 0.35,         # Queue building up
    'latency': 0.5,        # High latency
    'partial': 0.45,       # Partial failure
    'degradation': 0.5     # Performance degradation
}

# ── LOW Keywords (weight 0.05 to 0.2) ──
# These words indicate non-urgent issues
LOW_KEYWORDS = {
    'info': 0.1,              # Informational
    'notice': 0.15,           # Just a notice
    'scheduled': 0.1,         # Planned activity
    'maintenance': 0.1,       # Maintenance task
    'update': 0.15,           # Update request
    'minor bug': 0.2,         # Minor bug
    'cosmetic': 0.1,          # Visual/cosmetic issue
    'typo': 0.05,             # Typo in text
    'enhancement': 0.1,       # Feature request
    'feature request': 0.05,  # New feature request
    'suggestion': 0.05,       # Just a suggestion
    'low priority': 0.1       # Marked low priority
}


# =============================================================================
# SENTIMENT WORDS
# Sentiment Analysis detects the TONE of the incident text.
# Negative words = urgent/alarming tone → increases urgency
# Positive words = resolved/stable tone → decreases urgency
# =============================================================================

# These words indicate URGENCY or ALARM (negative sentiment)
NEGATIVE_SENTIMENT = {
    'urgent', 'immediately', 'asap', 'critical', 'severe',
    'dangerous', 'threatening', 'alarming', 'devastating',
    'disastrous', 'terrible', 'horrible', 'worst', 'catastrophe',
    'nightmare', 'panic', 'escalate', 'desperate', 'breaking',
    'destroyed', 'wiped', 'hacked', 'stolen', 'exposed',
    'vulnerable', 'risk', 'threat', 'attack', 'breach'
}

# These words indicate things are OKAY or FIXED (positive sentiment)
POSITIVE_SENTIMENT = {
    'resolved', 'fixed', 'working', 'recovered', 'restored',
    'stable', 'normal', 'okay', 'fine', 'improved',
    'patched', 'mitigated', 'contained', 'handled'
}


# =============================================================================
# SOURCE CRITICALITY MAPPING
# Different sources have different criticality levels.
# Security sources are most critical (1.0), support is less (0.5)
# =============================================================================
SOURCE_CRITICALITY = {
    'security': 1.0,       # Security alerts = most critical
    'server': 0.85,        # Server alerts = very critical
    'payment': 0.90,       # Payment system = very critical (money involved)
    'support': 0.50,       # Customer support = moderate
    'network': 0.80,       # Network issues = critical
    'database': 0.90,      # Database issues = very critical
    'application': 0.65,   # Application issues = moderate
    'other': 0.40          # Unknown source = low
}


# =============================================================================
# SYSTEM IMPACT MAPPING
# Different systems have different levels of business impact.
# Production systems are most impactful (1.0)
# =============================================================================
SYSTEM_IMPACT = {
    'production': 1.0,         # Production = highest impact
    'staging': 0.5,            # Staging = moderate
    'development': 0.2,        # Dev environment = low impact
    'authentication': 0.9,     # Login system = very high
    'payment gateway': 1.0,    # Payment = highest (revenue)
    'database': 0.95,          # Database = very high
    'api': 0.8,                # API = high
    'web server': 0.85,        # Web server = high
    'email': 0.5,              # Email = moderate
    'monitoring': 0.6,         # Monitoring = moderate
    'backup': 0.7,             # Backup = moderate-high
    'cdn': 0.7,                # CDN = moderate-high
    'load balancer': 0.9,      # Load balancer = very high
    'dns': 0.95,               # DNS = very high
    'firewall': 1.0,           # Firewall = highest
    'other': 0.4               # Unknown = low
}


# =============================================================================
# FUNCTION 1: Text Preprocessing
# Purpose: Cleans the text before analysis
# =============================================================================
def preprocess_text(text):
    """
    Cleans and prepares text for NLP analysis.
    
    Steps:
    1. Convert to lowercase (e.g., "SERVER CRASH" → "server crash")
    2. Remove special characters (e.g., "server-crash!" → "server crash")
    3. Remove extra spaces
    
    Parameters:
        text (str): Raw incident text
    
    Returns:
        str: Cleaned text ready for analysis
    """
    text = text.lower().strip()              # Step 1: Convert to lowercase
    text = re.sub(r'[^a-z0-9\s]', ' ', text) # Step 2: Remove special chars
    text = re.sub(r'\s+', ' ', text)          # Step 3: Remove extra spaces
    return text


# =============================================================================
# FUNCTION 2: Keyword Extraction
# Purpose: Finds important keywords in the incident text
#          This is a key NLP technique for text classification
# =============================================================================
def extract_keywords(text):
    """
    Extracts important keywords from the incident text.
    
    How it works:
    1. Checks if any CRITICAL keywords exist in the text
    2. Checks if any HIGH keywords exist
    3. Checks if any MEDIUM keywords exist
    4. Checks if any LOW keywords exist
    5. Sorts all found keywords by their weight (most important first)
    
    Parameters:
        text (str): Incident title + description text
    
    Returns:
        list: List of tuples → [(keyword, weight, level), ...]
              Example: [('crash', 1.0, 'Critical'), ('error', 0.7, 'High')]
    """
    text_lower = text.lower()
    found_keywords = []

    # Check for CRITICAL keywords
    for keyword, weight in CRITICAL_KEYWORDS.items():
        if keyword in text_lower:
            found_keywords.append((keyword, weight, 'Critical'))

    # Check for HIGH keywords
    for keyword, weight in HIGH_KEYWORDS.items():
        if keyword in text_lower:
            found_keywords.append((keyword, weight, 'High'))

    # Check for MEDIUM keywords
    for keyword, weight in MEDIUM_KEYWORDS.items():
        if keyword in text_lower:
            found_keywords.append((keyword, weight, 'Medium'))

    # Check for LOW keywords
    for keyword, weight in LOW_KEYWORDS.items():
        if keyword in text_lower:
            found_keywords.append((keyword, weight, 'Low'))

    # Sort by weight (highest first)
    found_keywords.sort(key=lambda x: x[1], reverse=True)
    return found_keywords


# =============================================================================
# FUNCTION 3: Sentiment Analysis
# Purpose: Detects the urgency/tone of the text
#          Negative tone = more urgent, Positive tone = less urgent
#
# This is a key AI technique - understanding human language emotion
# =============================================================================
def analyze_sentiment(text):
    """
    Analyzes the sentiment (emotional tone) of incident text.
    
    How it works:
    1. Counts NEGATIVE words (urgent, critical, attack, etc.)
    2. Counts POSITIVE words (resolved, fixed, stable, etc.)
    3. Calculates ratio: (positive - negative) / total
    
    Parameters:
        text (str): Incident text to analyze
    
    Returns:
        float: Score from -1.0 to 1.0
               -1.0 = very negative/urgent (needs immediate attention)
                0.0 = neutral
               +1.0 = very positive/resolved (situation is under control)
    
    Example:
        "Server crashed, critical failure!" → -1.0 (very urgent)
        "Issue resolved, system stable"     → +0.5 (positive)
    """
    text_lower = text.lower()
    words = text_lower.split()

    # Count negative words (words that indicate urgency)
    neg_count = sum(1 for w in words if w in NEGATIVE_SENTIMENT)

    # Count positive words (words that indicate things are okay)
    pos_count = sum(1 for w in words if w in POSITIVE_SENTIMENT)

    # Also check for multi-word phrases (like "security breach")
    for phrase in NEGATIVE_SENTIMENT:
        if ' ' in phrase and phrase in text_lower:
            neg_count += 2  # Multi-word matches are more significant

    # Calculate sentiment score
    total = neg_count + pos_count
    if total == 0:
        return 0.0  # No sentiment words found = neutral

    sentiment = (pos_count - neg_count) / total
    return round(sentiment, 3)


# =============================================================================
# FUNCTION 4: Compute Urgency Score
# Purpose: How URGENT is this incident? (0.0 = not urgent, 1.0 = very urgent)
# =============================================================================
def compute_urgency_score(text, severity_input='unknown'):
    """
    Computes urgency score by combining:
    1. Keyword analysis - what keywords were found in the text
    2. Severity input - what the user said about severity
    3. Sentiment adjustment - how urgent the text tone sounds
    
    Parameters:
        text (str): Incident text
        severity_input (str): User's severity estimate (critical/high/medium/low)
    
    Returns:
        float: Urgency score from 0.0 to 1.0
    
    Example:
        "Production database crash, all services down" → 0.95 (very urgent)
        "Minor UI cosmetic bug" → 0.15 (not urgent)
    """
    # Step 1: Find keywords in the text
    keywords = extract_keywords(text)

    # Step 2: Calculate base score from keywords
    if not keywords:
        base_score = 0.3  # No keywords found = default moderate score
    else:
        # Take the top 5 keyword weights and average them
        weights = [k[1] for k in keywords[:5]]
        base_score = sum(weights) / len(weights)

    # Step 3: Adjust based on user's severity input
    severity_boost = {
        'critical': 0.25,   # Critical → boost urgency by 0.25
        'high': 0.15,       # High → boost by 0.15
        'medium': 0.05,     # Medium → small boost
        'low': -0.1,        # Low → reduce urgency
        'unknown': 0.0      # Unknown → no change
    }
    boost = severity_boost.get(severity_input.lower(), 0.0)

    # Step 4: Adjust based on sentiment (negative sentiment = more urgent)
    sentiment = analyze_sentiment(text)
    sentiment_adjustment = -sentiment * 0.15  # Negative sentiment increases urgency

    # Step 5: Combine all scores, keep between 0.0 and 1.0
    final_score = min(1.0, max(0.0, base_score + boost + sentiment_adjustment))
    return round(final_score, 3)


# =============================================================================
# FUNCTION 5: Compute Business Impact
# Purpose: How much does this incident AFFECT THE BUSINESS? (0.0 to 1.0)
# =============================================================================
def compute_business_impact(text, system_affected, source):
    """
    Computes business impact by analyzing:
    1. Which system is affected (payment gateway = highest impact)
    2. Which source reported it (security = most critical)
    3. Text analysis for business-related words
    
    Parameters:
        text (str): Incident description
        system_affected (str): Which system is affected
        source (str): Where the incident report came from
    
    Returns:
        float: Business impact score from 0.0 to 1.0
    
    Example:
        Source=security, System=payment_gateway → 0.95 (very high impact)
        Source=support, System=email → 0.45 (moderate impact)
    """
    # Get system impact score from our mapping
    system_score = SYSTEM_IMPACT.get(system_affected.lower(), 0.4)

    # Get source impact score from our mapping
    source_score = SOURCE_CRITICALITY.get(source.lower(), 0.4)

    # Analyze text for business impact keywords
    text_lower = text.lower()
    impact_modifiers = 0.0

    # Check if ALL users/customers are affected (high impact)
    if any(w in text_lower for w in ['all users', 'entire system', 'company-wide', 'all customers']):
        impact_modifiers += 0.2

    # Check if REVENUE/MONEY is affected (high impact)
    if any(w in text_lower for w in ['revenue', 'financial', 'payment', 'billing', 'money']):
        impact_modifiers += 0.15

    # Check if DATA is at risk (high impact)
    if any(w in text_lower for w in ['data loss', 'data breach', 'customer data', 'personal information']):
        impact_modifiers += 0.2

    # Check if COMPLIANCE/LEGAL issues (high impact)
    if any(w in text_lower for w in ['compliance', 'regulatory', 'legal', 'gdpr', 'hipaa']):
        impact_modifiers += 0.15

    # Check if only SOME users affected (lower impact)
    if any(w in text_lower for w in ['some users', 'few users', 'minor']):
        impact_modifiers -= 0.1

    # Combine: 40% system + 30% source + 30% text analysis
    combined = (system_score * 0.4) + (source_score * 0.3) + (impact_modifiers * 0.3)

    # Keep between 0.0 and 1.0
    return round(min(1.0, max(0.0, combined + 0.1)), 3)


# =============================================================================
# FUNCTION 6: Compute Reliability Score
# Purpose: How TRUSTWORTHY is this incident report? (0.0 to 1.0)
#          Automated monitoring is more reliable than manual customer reports
# =============================================================================
def compute_reliability_score(source, text):
    """
    Computes how reliable/trustworthy the incident report is.
    
    Factors:
    1. Source reliability - automated systems > human reports
    2. Report specificity - more details = more reliable
    
    Parameters:
        source (str): Where the report came from (server/support/security)
        text (str): The incident description
    
    Returns:
        float: Reliability score from 0.0 to 1.0
    
    Example:
        Server monitoring alert with error codes → 0.95 (very reliable)
        Customer complaint with no details → 0.50 (less reliable)
    """
    # Different sources have different base reliability
    source_reliability = {
        'server': 0.9,       # Server monitoring = very reliable (automated)
        'security': 0.85,    # Security tools = reliable (automated)
        'payment': 0.85,     # Payment system = reliable (automated)
        'network': 0.8,      # Network tools = reliable
        'database': 0.9,     # Database alerts = very reliable
        'monitoring': 0.95,  # Monitoring system = most reliable
        'support': 0.5,      # Customer support = less reliable (human reports)
        'application': 0.7,  # App alerts = moderate
        'other': 0.4         # Unknown = low reliability
    }

    base_reliability = source_reliability.get(source.lower(), 0.5)

    # Check if the report has SPECIFIC details (more specific = more reliable)
    text_lower = text.lower()
    specificity_bonus = 0.0

    # Check for technical details
    if any(w in text_lower for w in ['error code', 'stack trace', 'log file', 'error message']):
        specificity_bonus += 0.1  # Has error codes = more reliable

    if any(w in text_lower for w in ['timestamp', 'time:', 'at ', 'since']):
        specificity_bonus += 0.05  # Has timestamps = more reliable

    if any(w in text_lower for w in ['ip address', 'server name', 'hostname', 'port']):
        specificity_bonus += 0.05  # Has server details = more reliable

    if len(text.split()) > 30:
        specificity_bonus += 0.05  # Longer = more detailed = more reliable

    # Combine and keep between 0.0 and 1.0
    return round(min(1.0, max(0.0, base_reliability + specificity_bonus)), 3)


# =============================================================================
# FUNCTION 7: Get Source Criticality
# Purpose: Returns criticality score for the incident source
# =============================================================================
def get_source_criticality(source):
    """
    Returns how critical the source is.
    Security = 1.0 (most critical), Support = 0.5 (moderate)
    """
    return SOURCE_CRITICALITY.get(source.lower(), 0.4)


# =============================================================================
# MAIN FUNCTION: Analyze Incident
# Purpose: This is the MAIN function that performs ALL NLP analysis
#          It calls all the above functions and returns combined results
# =============================================================================
def analyze_incident(title, description, source, system_affected, severity_input='unknown'):
    """
    ★ MAIN ANALYSIS FUNCTION ★
    
    Performs comprehensive NLP analysis on an incident.
    This function is the heart of Module 2.
    
    Steps:
    1. Combine title + description into one text
    2. Extract keywords from the text
    3. Analyze sentiment (positive/negative tone)
    4. Compute urgency score
    5. Compute business impact score
    6. Compute reliability score
    7. Get source criticality score
    
    Parameters:
        title (str): Incident title (e.g., "Server Crash")
        description (str): Detailed description
        source (str): Where it came from (server/security/payment/support)
        system_affected (str): Which system is affected
        severity_input (str): User's severity estimate
    
    Returns:
        dict: Dictionary with ALL computed scores and extracted data
    """
    # Step 1: Combine title and description for analysis
    full_text = f"{title} {description}"

    # Step 2: Extract keywords from the text
    keywords = extract_keywords(full_text)
    keyword_list = [k[0] for k in keywords[:8]]  # Take top 8 keywords

    # Step 3: Analyze sentiment (urgency tone)
    sentiment = analyze_sentiment(full_text)

    # Step 4: Compute urgency score (0.0 to 1.0)
    urgency = compute_urgency_score(full_text, severity_input)

    # Step 5: Compute business impact (0.0 to 1.0)
    impact = compute_business_impact(full_text, system_affected, source)

    # Step 6: Compute reliability score (0.0 to 1.0)
    reliability = compute_reliability_score(source, full_text)

    # Step 7: Get source criticality (0.0 to 1.0)
    src_criticality = get_source_criticality(source)

    # Return all results as a dictionary
    return {
        'urgency_score': urgency,               # How urgent? (0.0 to 1.0)
        'business_impact': impact,              # Business impact? (0.0 to 1.0)
        'reliability_score': reliability,        # How reliable? (0.0 to 1.0)
        'source_criticality': src_criticality,   # Source criticality (0.0 to 1.0)
        'sentiment_score': sentiment,            # Sentiment (-1.0 to +1.0)
        'keywords': ', '.join(keyword_list),     # Keywords as comma-separated string
        'keyword_details': keywords              # Full keyword details
    }
