# =============================================================================
# MODULE 3: AI PRIORITY SCORING ENGINE (priority_engine.py)
#
# This module calculates the FINAL PRIORITY SCORE for each incident.
#
# ★ PRIORITY SCORE FORMULA ★
# ┌─────────────────────────────────────────────────────────────────┐
# │  Priority Score = (Urgency × 0.4)                              │
# │                 + (Business Impact × 0.3)                      │
# │                 + (Reliability × 0.2)                          │
# │                 + (Source Criticality × 0.1)                   │
# └─────────────────────────────────────────────────────────────────┘
#
# All 4 scores are between 0.0 and 1.0 (from Module 2 - NLP Analyzer)
# The weights (0.4, 0.3, 0.2, 0.1) add up to 1.0 (100%)
#
# ★ PRIORITY LEVELS ★
# ┌────────────────────────────────────┐
# │  Score ≥ 0.75  →  Critical  🔴    │
# │  Score ≥ 0.55  →  High      🟠    │
# │  Score ≥ 0.35  →  Medium    🟡    │
# │  Score < 0.35  →  Low       🟢    │
# └────────────────────────────────────┘
# =============================================================================


# =============================================================================
# FUNCTION 1: Compute Priority Score
# Purpose: Applies the weighted formula to calculate final score
# This is the CORE AI SCORING function
# =============================================================================
def compute_priority_score(urgency, business_impact, reliability, source_criticality):
    """
    ★ CORE AI FORMULA ★
    
    Computes the final priority score using the weighted formula:
    
    Priority Score = (Urgency × 0.4) + (Impact × 0.3) + (Reliability × 0.2) + (Source × 0.1)
    
    Why these weights?
    - Urgency (40%): Most important - how quickly does this need attention?
    - Business Impact (30%): Second most important - how much revenue/users affected?
    - Reliability (20%): Important - is this report trustworthy?
    - Source Criticality (10%): Least weight - what type of source reported it?
    
    Parameters:
        urgency (float): Urgency score from 0.0 to 1.0
        business_impact (float): Business impact score from 0.0 to 1.0
        reliability (float): Reliability score from 0.0 to 1.0
        source_criticality (float): Source criticality score from 0.0 to 1.0
    
    Returns:
        float: Final priority score from 0.0 to 1.0
    
    Example:
        urgency=0.9, impact=0.85, reliability=0.8, source=1.0
        Score = (0.9 × 0.4) + (0.85 × 0.3) + (0.8 × 0.2) + (1.0 × 0.1)
        Score = 0.36 + 0.255 + 0.16 + 0.1 = 0.875 → Critical!
    """
    # Apply the weighted formula
    score = (
        urgency * 0.4 +              # 40% weight for urgency
        business_impact * 0.3 +       # 30% weight for business impact
        reliability * 0.2 +           # 20% weight for reliability
        source_criticality * 0.1      # 10% weight for source criticality
    )

    # Make sure score stays between 0.0 and 1.0
    # min(1.0, ...) ensures it doesn't go above 1.0
    # max(0.0, ...) ensures it doesn't go below 0.0
    return round(min(1.0, max(0.0, score)), 3)


# =============================================================================
# FUNCTION 2: Assign Priority Level
# Purpose: Converts the numeric score into a human-readable level
# =============================================================================
def assign_priority_level(score):
    """
    Converts a numeric priority score into a text label.
    
    ┌──────────────────────────────────────────┐
    │  Score Range    →    Priority Level       │
    │  0.75 to 1.00  →    Critical   (🔴)     │
    │  0.55 to 0.74  →    High       (🟠)     │
    │  0.35 to 0.54  →    Medium     (🟡)     │
    │  0.00 to 0.34  →    Low        (🟢)     │
    └──────────────────────────────────────────┘
    
    Parameters:
        score (float): Priority score from 0.0 to 1.0
    
    Returns:
        str: 'Critical', 'High', 'Medium', or 'Low'
    """
    if score >= 0.75:
        return 'Critical'    # 🔴 Needs immediate attention
    elif score >= 0.55:
        return 'High'        # 🟠 Needs prompt attention
    elif score >= 0.35:
        return 'Medium'      # 🟡 Can wait, but address soon
    else:
        return 'Low'         # 🟢 Can be scheduled later


# =============================================================================
# FUNCTION 3: Get Priority Color
# Purpose: Returns the CSS color for each priority level (for the UI)
# =============================================================================
def get_priority_color(level):
    """
    Returns the CSS color for displaying priority in the web interface.
    
    Parameters:
        level (str): Priority level ('Critical', 'High', 'Medium', 'Low')
    
    Returns:
        str: Hex color code
    """
    colors = {
        'Critical': '#ef4444',   # Red color for critical
        'High': '#f97316',       # Orange color for high
        'Medium': '#eab308',     # Yellow color for medium
        'Low': '#22c55e'         # Green color for low
    }
    return colors.get(level, '#6b7280')  # Gray as default


# =============================================================================
# FUNCTION 4: Get Priority Badge Class
# Purpose: Returns the CSS class name for priority badges in HTML
# =============================================================================
def get_priority_badge_class(level):
    """
    Returns the CSS class for styling priority badges in the HTML.
    
    Parameters:
        level (str): Priority level
    
    Returns:
        str: CSS class name (e.g., 'badge-critical')
    """
    classes = {
        'Critical': 'badge-critical',
        'High': 'badge-high',
        'Medium': 'badge-medium',
        'Low': 'badge-low'
    }
    return classes.get(level, 'badge-low')


# =============================================================================
# MAIN FUNCTION: Prioritize Incident
# Purpose: Takes NLP analysis results and computes final priority
#          This is the function called from app.py
# =============================================================================
def prioritize_incident(analysis_results):
    """
    ★ MAIN PRIORITIZATION FUNCTION ★
    
    Takes the results from Module 2 (NLP Analyzer) and:
    1. Computes the final priority score using the weighted formula
    2. Assigns a priority level (Critical/High/Medium/Low)
    3. Gets the display color and CSS class
    
    Parameters:
        analysis_results (dict): Results from nlp_analyzer.analyze_incident()
                                 Contains: urgency_score, business_impact,
                                 reliability_score, source_criticality
    
    Returns:
        dict: Same dictionary with added fields:
              - priority_score (float)
              - priority_level (str)
              - priority_color (str)
              - priority_badge (str)
    """
    # Step 1: Calculate priority score using the formula
    score = compute_priority_score(
        analysis_results['urgency_score'],       # From NLP analyzer
        analysis_results['business_impact'],     # From NLP analyzer
        analysis_results['reliability_score'],   # From NLP analyzer
        analysis_results['source_criticality']   # From NLP analyzer
    )

    # Step 2: Assign priority level based on score
    level = assign_priority_level(score)

    # Step 3: Add results to the analysis dictionary
    analysis_results['priority_score'] = score                    # e.g., 0.875
    analysis_results['priority_level'] = level                    # e.g., 'Critical'
    analysis_results['priority_color'] = get_priority_color(level)  # e.g., '#ef4444'
    analysis_results['priority_badge'] = get_priority_badge_class(level)  # e.g., 'badge-critical'

    return analysis_results
