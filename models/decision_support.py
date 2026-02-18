# =============================================================================
# MODULE 5: INTELLIGENT DECISION SUPPORT (decision_support.py)
#
# This module generates ACTIONABLE RECOMMENDATIONS for engineers.
# Instead of just showing a priority score, it tells engineers:
#   - What ACTION to take (Immediate / Monitor / Schedule)
#   - Which TEAM should handle it
#   - How quickly to RESPOND
#   - Whether to ESCALATE
#   - Additional NOTES and warnings
#
# This converts AI analysis into practical, human-friendly advice.
#
# ★ THREE ACTION LEVELS ★
# ┌──────────────────────────────────────────────────────┐
# │  1. 🚨 Immediate Action Required (Critical/High)    │
# │  2. 👁️  Monitor Closely (High/Medium)                │
# │  3. 📅 Schedule Later (Low)                         │
# └──────────────────────────────────────────────────────┘
# =============================================================================


# =============================================================================
# FUNCTION 1: Get Action Recommendation
# Purpose: Decides what action should be taken based on priority
# =============================================================================
def get_action_recommendation(priority_score, priority_level, sentiment_score, is_duplicate):
    """
    Determines the recommended action based on the incident's priority.
    
    Decision Logic:
    ┌────────────────────────────────────────────────────────────┐
    │  If Duplicate  →  Monitor Closely (it's already tracked)  │
    │  If Critical   →  Immediate Action Required               │
    │  If High       →  Check sentiment:                        │
    │                    Very negative? → Immediate Action       │
    │                    Otherwise     → Monitor Closely          │
    │  If Medium     →  Monitor Closely                          │
    │  If Low        →  Schedule Later                           │
    └────────────────────────────────────────────────────────────┘
    
    Parameters:
        priority_score (float): Priority score from 0.0 to 1.0
        priority_level (str): 'Critical', 'High', 'Medium', or 'Low'
        sentiment_score (float): Sentiment from -1.0 to +1.0
        is_duplicate (bool): True if this is a duplicate incident
    
    Returns:
        str: 'Immediate Action Required', 'Monitor Closely', or 'Schedule Later'
    """
    # If it's a duplicate → just monitor (original is being handled)
    if is_duplicate:
        return 'Monitor Closely'

    # Critical incidents → always need immediate action
    if priority_level == 'Critical':
        return 'Immediate Action Required'

    # High priority incidents → check the sentiment
    elif priority_level == 'High':
        # If the tone is very negative/urgent (sentiment < -0.3)
        if sentiment_score < -0.3:
            return 'Immediate Action Required'
        # Otherwise, just monitor closely
        return 'Monitor Closely'

    # Medium priority → monitor
    elif priority_level == 'Medium':
        return 'Monitor Closely'

    # Low priority → schedule for later
    else:
        return 'Schedule Later'


# =============================================================================
# FUNCTION 2: Get Recommendation Icon
# Purpose: Returns the Font Awesome icon class for each action type
# =============================================================================
def get_recommendation_icon(action):
    """
    Returns the icon CSS class for displaying in the web interface.
    
    Parameters:
        action (str): Action recommendation text
    
    Returns:
        str: Font Awesome icon class
    """
    icons = {
        'Immediate Action Required': 'fa-exclamation-triangle',  # ⚠️ Warning triangle
        'Monitor Closely': 'fa-eye',                              # 👁️ Eye icon
        'Schedule Later': 'fa-clock'                              # 🕐 Clock icon
    }
    return icons.get(action, 'fa-info-circle')


# =============================================================================
# FUNCTION 3: Get Recommendation Color
# Purpose: Returns the display color for each action type
# =============================================================================
def get_recommendation_color(action):
    """
    Returns the CSS color for each recommendation type.
    
    Parameters:
        action (str): Action recommendation text
    
    Returns:
        str: Hex color code
    """
    colors = {
        'Immediate Action Required': '#ef4444',  # Red = urgent
        'Monitor Closely': '#f59e0b',            # Yellow/amber = caution
        'Schedule Later': '#10b981'              # Green = not urgent
    }
    return colors.get(action, '#6b7280')


# =============================================================================
# FUNCTION 4: Get Recommendation Details
# Purpose: Generates DETAILED advice for engineers including:
#          - Summary message
#          - Which team should handle it
#          - Expected response time
#          - Whether to escalate
#          - Additional action items
# =============================================================================
def get_recommendation_details(priority_level, keywords, source, is_duplicate):
    """
    Generates detailed, actionable recommendations for the engineering team.
    
    This is what makes the system an "Intelligent Decision Support" system:
    - Instead of just saying "Priority: High", it says:
      "Assign to senior engineer, monitor metrics, prepare rollback plan"
    
    Parameters:
        priority_level (str): 'Critical', 'High', 'Medium', or 'Low'
        keywords (str or list): Extracted keywords from the incident
        source (str): Incident source (server/security/payment/support)
        is_duplicate (bool): Whether this is a duplicate incident
    
    Returns:
        dict: {
            'summary': Brief summary message,
            'suggested_team': Which team should handle this,
            'estimated_response_time': How quickly to respond,
            'escalation_needed': True/False,
            'additional_notes': List of action items
        }
    """
    # Initialize the details dictionary
    details = {
        'summary': '',
        'suggested_team': '',
        'estimated_response_time': '',
        'escalation_needed': False,
        'additional_notes': []
    }

    # ── Suggest which team should handle this incident ──
    # Based on the source, we recommend the appropriate team
    team_mapping = {
        'server': 'Infrastructure Team',
        'security': 'Security Operations Center (SOC)',
        'payment': 'Payment & Finance Team',
        'support': 'Customer Support Escalation Team',
        'network': 'Network Operations Team',
        'database': 'Database Administration Team',
        'application': 'Application Development Team',
        'other': 'General IT Operations'
    }
    details['suggested_team'] = team_mapping.get(source.lower(), 'General IT Operations')

    # ── Generate recommendations based on priority level ──

    if priority_level == 'Critical':
        # 🚨 CRITICAL: Everything needs to happen NOW
        details['summary'] = '🚨 CRITICAL: This incident requires immediate attention. All affected systems may be impacted.'
        details['estimated_response_time'] = 'Within 15 minutes'
        details['escalation_needed'] = True
        details['additional_notes'] = [
            'Notify on-call engineer immediately',
            'Prepare incident war room',
            'Begin impact assessment',
            'Notify stakeholders within 30 minutes'
        ]

    elif priority_level == 'High':
        # ⚠️ HIGH: Needs prompt attention
        details['summary'] = '⚠️ HIGH: This incident needs prompt attention. System performance may be degraded.'
        details['estimated_response_time'] = 'Within 1 hour'
        details['escalation_needed'] = True
        details['additional_notes'] = [
            'Assign to senior engineer',
            'Monitor system metrics closely',
            'Prepare rollback plan if needed'
        ]

    elif priority_level == 'Medium':
        # 📋 MEDIUM: Address in current work cycle
        details['summary'] = '📋 MEDIUM: This incident should be addressed in the current work cycle.'
        details['estimated_response_time'] = 'Within 4 hours'
        details['escalation_needed'] = False
        details['additional_notes'] = [
            'Add to sprint backlog',
            'Monitor for escalation',
            'Document findings'
        ]

    else:
        # 📝 LOW: Can be scheduled for maintenance
        details['summary'] = '📝 LOW: This incident can be scheduled for routine maintenance.'
        details['estimated_response_time'] = 'Within 24-48 hours'
        details['escalation_needed'] = False
        details['additional_notes'] = [
            'Schedule during next maintenance window',
            'Batch with similar low-priority items'
        ]

    # ── Add duplicate warning if applicable ──
    if is_duplicate:
        details['additional_notes'].insert(0,
            '🔄 DUPLICATE DETECTED: This may be a repeat of an existing incident. Review linked incident.')

    # ── Add keyword-specific advice ──
    # If certain keywords were found, add specialized notes
    keyword_str = ' '.join(keywords) if isinstance(keywords, list) else keywords.lower()

    if 'security' in keyword_str or 'breach' in keyword_str:
        details['additional_notes'].append(
            '🔒 Security-related: Follow security incident response protocol')

    if 'data loss' in keyword_str:
        details['additional_notes'].append(
            '💾 Data loss detected: Initiate backup recovery procedures')

    if 'payment' in keyword_str:
        details['additional_notes'].append(
            '💳 Payment system affected: Monitor transaction processing')

    return details


# =============================================================================
# MAIN FUNCTION: Generate Full Recommendation
# Purpose: Creates the COMPLETE recommendation package
#          This is the function called from app.py
# =============================================================================
def generate_full_recommendation(analysis_results):
    """
    ★ MAIN DECISION SUPPORT FUNCTION ★
    
    Takes the complete analysis results and generates:
    1. Action recommendation (Immediate/Monitor/Schedule)
    2. Icon for display
    3. Color for display
    4. Detailed recommendations (team, time, notes)
    
    Parameters:
        analysis_results (dict): Complete analysis from the AI pipeline
                                 Contains: priority_score, priority_level,
                                 sentiment_score, is_duplicate, keywords, source
    
    Returns:
        dict: Complete recommendation package with:
              - action_recommendation (str)
              - action_icon (str)
              - action_color (str)
              - details (dict with team, time, notes)
    """
    # Step 1: Determine the action (Immediate/Monitor/Schedule)
    action = get_action_recommendation(
        analysis_results.get('priority_score', 0),
        analysis_results.get('priority_level', 'Low'),
        analysis_results.get('sentiment_score', 0),
        analysis_results.get('is_duplicate', False)
    )

    # Step 2: Generate detailed recommendations
    details = get_recommendation_details(
        analysis_results.get('priority_level', 'Low'),
        analysis_results.get('keywords', ''),
        analysis_results.get('source', 'other'),
        analysis_results.get('is_duplicate', False)
    )

    # Step 3: Return the complete recommendation package
    return {
        'action_recommendation': action,              # e.g., "Immediate Action Required"
        'action_icon': get_recommendation_icon(action),  # e.g., "fa-exclamation-triangle"
        'action_color': get_recommendation_color(action),  # e.g., "#ef4444"
        'details': details                              # Team, time, notes dict
    }
