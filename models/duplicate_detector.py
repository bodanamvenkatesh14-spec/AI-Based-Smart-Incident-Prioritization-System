# =============================================================================
# MODULE 4: DUPLICATE INCIDENT DETECTION (duplicate_detector.py)
#
# This module detects DUPLICATE or SIMILAR incidents using AI techniques.
#
# Why is this needed?
# - Multiple teams may report the same server crash
# - Repeated incidents clutter the queue
# - Engineers waste time investigating the same issue twice
#
# ★ AI TECHNIQUES USED ★
#
# 1. TF-IDF (Term Frequency - Inverse Document Frequency)
#    - A mathematical method to find IMPORTANT words in a document
#    - TF = how often a word appears in THIS document
#    - IDF = how RARE this word is across ALL documents
#    - Words that appear often in one doc but rarely in others = IMPORTANT
#
# 2. Cosine Similarity
#    - Measures how SIMILAR two documents are
#    - Converts documents to vectors (number arrays)
#    - Calculates the angle between the two vectors
#    - Result: 0.0 = completely different, 1.0 = exactly the same
#    - Threshold: If similarity ≥ 0.45, we flag as DUPLICATE
#
# ★ EXAMPLE ★
# Incident A: "Database server crash in production"
# Incident B: "Production database server has crashed"
# Cosine Similarity = 0.85 → DUPLICATE! (above 0.45 threshold)
# =============================================================================


# ─── Import Required Libraries ──────────────────────────────────────

# re = Regular Expressions for text cleaning
import re

# math = for mathematical operations (square root, logarithm)
import math

# Counter = counts how many times each word appears
from collections import Counter


# =============================================================================
# FUNCTION 1: Text Preprocessing (Clean + Tokenize)
# Purpose: Cleans text and splits it into individual words (tokens)
#          Also removes "stop words" (common words like "the", "is", "a")
# =============================================================================
def preprocess_text(text):
    """
    Cleans text and converts it to a list of meaningful words.
    
    Steps:
    1. Convert to lowercase: "Server CRASH" → "server crash"
    2. Remove special characters: "server-crash!" → "server crash"
    3. Remove extra spaces
    4. Remove stop words: "the server is down" → ["server", "down"]
    
    Stop words are common English words that don't carry meaning
    for our analysis (the, is, a, an, etc.)
    
    Parameters:
        text (str): Raw text to preprocess
    
    Returns:
        list: List of cleaned, meaningful words
    
    Example:
        Input: "The main production server has crashed!"
        Output: ['main', 'production', 'server', 'crashed']
    """
    # Step 1: Convert to lowercase and remove leading/trailing spaces
    text = text.lower().strip()

    # Step 2: Remove all special characters (keep only letters, numbers, spaces)
    text = re.sub(r'[^a-z0-9\s]', ' ', text)

    # Step 3: Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)

    # Step 4: Define stop words - common words to remove
    # These words appear in almost every sentence and don't help comparison
    stop_words = {
        'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been',
        'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
        'would', 'could', 'should', 'may', 'might', 'can', 'shall',
        'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
        'as', 'into', 'through', 'during', 'before', 'after', 'above',
        'below', 'between', 'out', 'off', 'over', 'under', 'again',
        'further', 'then', 'once', 'here', 'there', 'when', 'where',
        'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more',
        'most', 'other', 'some', 'such', 'no', 'not', 'only', 'own',
        'same', 'so', 'than', 'too', 'very', 'just', 'because', 'but',
        'and', 'or', 'if', 'while', 'about', 'up', 'it', 'its', 'this',
        'that', 'these', 'those', 'i', 'we', 'they', 'he', 'she'
    }

    # Step 5: Split into words and remove stop words
    words = text.split()
    words = [w for w in words if w not in stop_words and len(w) > 1]

    return words


# =============================================================================
# FUNCTION 2: Compute TF (Term Frequency)
# Purpose: Calculates how often each word appears in ONE document
#
# Formula: TF(word) = (times word appears) / (total words in document)
#
# Example:
#   Document: ["server", "crash", "server", "down"]
#   TF("server") = 2/4 = 0.5 (appears 2 times out of 4 words)
#   TF("crash")  = 1/4 = 0.25
#   TF("down")   = 1/4 = 0.25
# =============================================================================
def compute_tf(words):
    """
    Computes Term Frequency (TF) for each word in a document.
    
    TF tells us: "How important is this word in THIS document?"
    Higher TF = word appears more often = more important in this document
    
    Parameters:
        words (list): List of words in the document
    
    Returns:
        dict: {word: frequency} where frequency is between 0.0 and 1.0
    """
    # Count how many times each word appears
    word_count = Counter(words)
    # Example: Counter({'server': 2, 'crash': 1, 'down': 1})

    total_words = len(words)
    if total_words == 0:
        return {}

    # Calculate TF for each word: count / total
    tf = {word: count / total_words for word, count in word_count.items()}
    return tf


# =============================================================================
# FUNCTION 3: Compute IDF (Inverse Document Frequency)
# Purpose: Calculates how RARE each word is across ALL documents
#
# Formula: IDF(word) = log((total documents + 1) / (documents containing word + 1)) + 1
#
# The "+1" is called "smoothing" - prevents division by zero
#
# Why IDF matters:
# - Common words like "error" appear in many documents → LOW IDF
# - Rare words like "ransomware" appear in few documents → HIGH IDF
# - Rare words are MORE USEFUL for identifying unique incidents
# =============================================================================
def compute_idf(documents):
    """
    Computes Inverse Document Frequency (IDF) for all words across all documents.
    
    IDF tells us: "How RARE is this word across all documents?"
    Higher IDF = word is more rare = more useful for distinguishing documents
    
    Parameters:
        documents (list): List of lists, where each inner list is words from one document
                          Example: [['server', 'crash'], ['payment', 'error']]
    
    Returns:
        dict: {word: idf_score}
    """
    n_docs = len(documents)
    if n_docs == 0:
        return {}

    # Count how many documents each word appears in
    doc_freq = Counter()
    for doc_words in documents:
        unique_words = set(doc_words)  # Get unique words in this document
        for word in unique_words:
            doc_freq[word] += 1  # Count one occurrence per document

    # Calculate IDF for each word
    idf = {}
    for word, freq in doc_freq.items():
        # Smoothed IDF formula: log((N+1) / (df+1)) + 1
        idf[word] = math.log((n_docs + 1) / (freq + 1)) + 1

    return idf


# =============================================================================
# FUNCTION 4: Compute TF-IDF Vector
# Purpose: Combines TF and IDF to create a vector for each document
#
# TF-IDF = TF × IDF
#
# This is what makes TF-IDF special:
# - Words that appear often in ONE document AND rarely in OTHER documents
#   get HIGH TF-IDF scores
# - This highlights the UNIQUE and IMPORTANT words in each document
# =============================================================================
def compute_tfidf_vector(tf, idf, vocabulary):
    """
    Creates a TF-IDF vector for one document.
    
    TF-IDF(word) = TF(word) × IDF(word)
    
    Parameters:
        tf (dict): Term frequencies for this document
        idf (dict): Inverse document frequencies across all documents
        vocabulary (set): Set of all unique words across all documents
    
    Returns:
        dict: {word: tfidf_score} for each word in vocabulary
    """
    vector = {}
    for word in vocabulary:
        # TF-IDF = TF × IDF
        vector[word] = tf.get(word, 0.0) * idf.get(word, 0.0)
    return vector


# =============================================================================
# FUNCTION 5: Cosine Similarity
# Purpose: Measures how SIMILAR two documents are (0.0 to 1.0)
#
# How it works:
# 1. Each document is represented as a vector (list of TF-IDF scores)
# 2. We calculate the "angle" between these two vectors
# 3. If vectors point in the same direction → similar documents
#
# Formula:
#   cosine_similarity = dot_product(A, B) / (magnitude(A) × magnitude(B))
#
# Result:
#   1.0 = identical documents
#   0.0 = completely different documents
#   0.45+ = we consider it a duplicate (our threshold)
# =============================================================================
def cosine_similarity(vec1, vec2):
    """
    Computes cosine similarity between two TF-IDF vectors.
    
    ★ This is the KEY AI algorithm for duplicate detection ★
    
    Step 1: Calculate DOT PRODUCT (multiply matching elements and sum)
    Step 2: Calculate MAGNITUDE of each vector (length)
    Step 3: Divide dot product by product of magnitudes
    
    Parameters:
        vec1 (dict): TF-IDF vector of document 1
        vec2 (dict): TF-IDF vector of document 2
    
    Returns:
        float: Similarity score from 0.0 (different) to 1.0 (identical)
    
    Example:
        "server crash production" vs "production server crashed"
        → Cosine similarity = 0.85 (very similar = duplicate!)
    """
    # Step 1: Find words that exist in BOTH vectors
    common_keys = set(vec1.keys()) & set(vec2.keys())

    # Step 2: Calculate DOT PRODUCT
    # Multiply corresponding values and sum them up
    dot_product = sum(vec1[k] * vec2[k] for k in common_keys)

    # Step 3: Calculate MAGNITUDE (length) of each vector
    # Magnitude = square root of sum of squares
    magnitude1 = math.sqrt(sum(v ** 2 for v in vec1.values()))
    magnitude2 = math.sqrt(sum(v ** 2 for v in vec2.values()))

    # Avoid division by zero
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0

    # Step 4: Cosine Similarity = dot_product / (magnitude1 × magnitude2)
    return dot_product / (magnitude1 * magnitude2)


# =============================================================================
# MAIN FUNCTION: Check for Duplicates
# Purpose: Compares a new incident against ALL existing incidents
#          to find if it's a duplicate
# =============================================================================
def check_for_duplicates(new_title, new_description, existing_incidents, threshold=0.45):
    """
    ★ MAIN DUPLICATE DETECTION FUNCTION ★
    
    Checks if a new incident is similar to any existing incident.
    
    Complete process:
    1. Preprocess new incident text (clean + tokenize)
    2. Preprocess all existing incident texts
    3. Compute TF (Term Frequency) for all documents
    4. Compute IDF (Inverse Document Frequency) across all documents
    5. Create TF-IDF vectors for all documents
    6. Calculate Cosine Similarity between new and each existing
    7. If highest similarity ≥ threshold (0.45) → it's a DUPLICATE
    
    Parameters:
        new_title (str): Title of the new incident
        new_description (str): Description of the new incident
        existing_incidents (list): List of existing incidents
                                   Each is a dict: {id, title, description}
        threshold (float): Similarity threshold (default 0.45)
                          0.45 = 45% similar or more = duplicate
    
    Returns:
        dict: {
            'is_duplicate': True/False,
            'duplicate_of': ID of most similar incident or None,
            'similarity_score': highest similarity score,
            'similar_incidents': top 5 most similar incidents
        }
    """
    # If no existing incidents, nothing to compare against
    if not existing_incidents:
        return {
            'is_duplicate': False,
            'duplicate_of': None,
            'similarity_score': 0.0,
            'similar_incidents': []
        }

    # ── STEP 1: Preprocess the NEW incident ──
    new_text = f"{new_title} {new_description}"
    new_words = preprocess_text(new_text)

    # ── STEP 2: Preprocess ALL existing incidents ──
    existing_texts = []     # Will hold word lists for each existing incident
    existing_ids = []       # Will hold IDs of existing incidents
    for inc in existing_incidents:
        inc_text = f"{inc['title']} {inc['description']}"
        existing_texts.append(preprocess_text(inc_text))
        existing_ids.append(inc['id'])

    # ── STEP 3: Prepare all documents for TF-IDF ──
    # Add the new incident to the list of all documents
    all_docs = existing_texts + [new_words]

    # ── STEP 4: Compute IDF across ALL documents ──
    idf = compute_idf(all_docs)

    # ── STEP 5: Build vocabulary (all unique words) ──
    vocabulary = set()
    for doc in all_docs:
        vocabulary.update(doc)

    # ── STEP 6: Compute TF-IDF vector for the NEW incident ──
    new_tf = compute_tf(new_words)
    new_tfidf = compute_tfidf_vector(new_tf, idf, vocabulary)

    # ── STEP 7: Compare with EACH existing incident ──
    similarities = []
    for i, doc_words in enumerate(existing_texts):
        # Compute TF-IDF vector for this existing incident
        doc_tf = compute_tf(doc_words)
        doc_tfidf = compute_tfidf_vector(doc_tf, idf, vocabulary)

        # Calculate cosine similarity between new and this existing incident
        sim = cosine_similarity(new_tfidf, doc_tfidf)
        similarities.append((existing_ids[i], round(sim, 3)))

    # ── STEP 8: Sort by similarity (most similar first) ──
    similarities.sort(key=lambda x: x[1], reverse=True)

    # ── STEP 9: Check if most similar exceeds threshold ──
    if similarities and similarities[0][1] >= threshold:
        # YES - it's a duplicate!
        return {
            'is_duplicate': True,
            'duplicate_of': similarities[0][0],        # ID of the most similar
            'similarity_score': similarities[0][1],     # How similar (e.g., 0.85)
            'similar_incidents': similarities[:5]       # Top 5 similar incidents
        }
    else:
        # NO - it's a unique incident
        return {
            'is_duplicate': False,
            'duplicate_of': None,
            'similarity_score': similarities[0][1] if similarities else 0.0,
            'similar_incidents': similarities[:5]
        }
