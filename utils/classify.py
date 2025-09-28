# from transformers import pipeline

# def load_classifier():
#     # Use a smaller, faster zero-shot classification model
#     return pipeline(
#         "zero-shot-classification",
#         model="typeform/distilbert-base-uncased-mnli",
#         device=-1  # Force CPU, avoids meta tensor issue
#     )
from transformers import pipeline
import re
from collections import Counter

# Category keywords mapping for better classification
CATEGORY_KEYWORDS = {
    "Tax and Revenue Policy": [
        "tax", "taxation", "revenue", "gst", "income tax", "customs", "excise", 
        "duty", "levy", "assessment", "collection", "taxpayer", "refund"
    ],
    "Education Reform": [
        "school", "university", "education", "student", "teacher", "curriculum", 
        "examination", "literacy", "learning", "academic", "scholarship", "fees"
    ],
    "Healthcare System": [
        "hospital", "doctor", "medicine", "treatment", "health", "medical", 
        "patient", "disease", "healthcare", "clinic", "surgery", "diagnosis"
    ],
    "Employment Generation": [
        "job", "employment", "unemployment", "career", "placement", "recruitment", 
        "work", "labour", "worker", "salary", "wage", "livelihood"
    ],
    "Agricultural Policy": [
        "farmer", "agriculture", "crop", "irrigation", "farming", "rural", 
        "subsidy", "harvest", "cultivation", "seeds", "fertilizer", "pesticide"
    ],
    "Infrastructure Development": [
        "road", "bridge", "transport", "construction", "infrastructure", "highway", 
        "railway", "airport", "port", "connectivity", "development", "project"
    ],
    "Digital Technology": [
        "digital", "internet", "technology", "online", "cyber", "e-governance", 
        "software", "data", "computer", "mobile", "app", "platform"
    ],
    "Environmental Protection": [
        "environment", "pollution", "climate", "green", "conservation", "forest", 
        "renewable", "energy", "waste", "carbon", "ecology", "sustainable"
    ],
    "Women Empowerment": [
        "women", "gender", "maternal", "female", "girl", "lady", "mother", 
        "pregnancy", "childcare", "safety", "empowerment", "rights"
    ],
    "Financial Services": [
        "bank", "banking", "loan", "credit", "finance", "money", "investment", 
        "insurance", "savings", "account", "financial", "fund"
    ],
    "Urban Development": [
        "city", "urban", "municipal", "town", "planning", "housing", "slum", 
        "water supply", "sanitation", "waste", "civic", "metropolitan"
    ],
    "Defense and Security": [
        "defense", "military", "security", "border", "army", "police", "force", 
        "protection", "safety", "law and order", "crime", "investigation"
    ],
    "Foreign Trade": [
        "export", "import", "trade", "international", "foreign", "commerce", 
        "business", "market", "goods", "services", "tariff", "quota"
    ],
    "Social Justice": [
        "reservation", "minority", "caste", "discrimination", "equality", "justice", 
        "rights", "quota", "scheduled", "backward", "tribe", "community"
    ],
    "Disaster Management": [
        "disaster", "emergency", "relief", "rescue", "calamity", "flood", 
        "earthquake", "cyclone", "drought", "fire", "evacuation", "rehabilitation"
    ]
}

def load_classifier():
    """Load zero-shot classification model"""
    return pipeline(
        "zero-shot-classification",
        model="typeform/distilbert-base-uncased-mnli",
        device=-1  # Force CPU
    )

def keyword_based_classification(text, top_k=3):
    """
    Classify text based on keyword matching.
    Returns top categories based on keyword frequency.
    """
    text_lower = text.lower()
    
    # Count keywords for each category
    category_scores = {}
    
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            # Count occurrences of each keyword
            score += len(re.findall(r'\b' + re.escape(keyword) + r'\b', text_lower))
        
        category_scores[category] = score
    
    # Sort by score and return top categories
    sorted_categories = sorted(category_scores.items(), key=lambda x: x[1], reverse=True)
    
    # Filter out categories with zero score
    non_zero_categories = [(cat, score) for cat, score in sorted_categories if score > 0]
    
    if non_zero_categories:
        return [cat for cat, score in non_zero_categories[:top_k]]
    else:
        # Fallback to traditional categories if no keywords match
        return ["Social Welfare", "General Policy", "Administrative"]

def hybrid_classification(classifier, text, max_length=1000):
    """
    Hybrid approach: Use keyword matching first, then zero-shot classification
    """
    # Truncate text if too long
    text_sample = text[:max_length] if len(text) > max_length else text
    
    # Try keyword-based classification first
    keyword_categories = keyword_based_classification(text_sample)
    
    if keyword_categories and keyword_categories[0] != "Social Welfare":
        return keyword_categories[0]
    
    # Fallback to zero-shot classification with reduced category set
    reduced_categories = [
        "Tax Policy", "Education", "Healthcare", "Employment", "Agriculture", 
        "Infrastructure", "Technology", "Environment", "Women's Rights", 
        "Banking", "Urban Planning", "Defense", "Trade", "Social Justice", 
        "Disaster Management"
    ]
    
    try:
        result = classifier(text_sample, candidate_labels=reduced_categories, multi_label=False)
        return result["labels"][0]
    except:
        return keyword_categories[0] if keyword_categories else "General Policy"
