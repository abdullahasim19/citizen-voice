"""
NLP Processor for Citizen Voice
Analyzes urban complaints using sentiment analysis and text classification
"""

import re
from transformers import pipeline
from typing import Dict, List, Tuple

# Initialize sentiment analysis pipeline
sentiment_analyzer = pipeline(
    "sentiment-analysis",
    model="distilbert-base-uncased-finetuned-sst-2-english",
    device=-1  # CPU
)

# Urban issue categories and their keywords
CATEGORIES = {
    "traffic": [
        "traffic", "congestion", "jam", "signal", "red light", "green light",
        "rush hour", "blocked", "stuck", "slow", "vehicles", "cars"
    ],
    "road_conditions": [
        "pothole", "broken", "damaged", "crack", "road", "street", "asphalt",
        "repair", "construction", "maintenance", "uneven", "flooded"
    ],
    "public_transit": [
        "bus", "metro", "train", "station", "stop", "route", "schedule",
        "delay", "late", "crowded", "fare", "ticket", "speedo", "orange line"
    ],
    "pedestrian_safety": [
        "sidewalk", "crossing", "pedestrian", "footpath", "zebra", "walk",
        "dangerous", "unsafe", "accident", "hit", "footbridge", "underpass"
    ],
    "parking": [
        "parking", "parked", "double", "illegal", "space", "lot", "garage",
        "encroachment", "blocked"
    ]
}

# Location patterns for Lahore
LAHORE_LOCATIONS = [
    "gulberg", "dha", "model town", "johar town", "bahria town", "cantt",
    "mall road", "liberty", "shadman", "iqbal town", "township", "wapda town",
    "garden town", "faisal town", "cavalry ground", "askari", "valencia",
    "lahore cantt", "walton", "ichhra", "anarkali", "data darbar", "badshahi mosque",
    "minar-e-pakistan", "shalimar", "wagah", "raiwind", "kot lakhpat"
]


def preprocess_text(text: str) -> str:
    """Clean and preprocess complaint text"""
    # Convert to lowercase
    text = text.lower()
    # Remove special characters but keep spaces
    text = re.sub(r'[^\w\s]', ' ', text)
    # Remove extra whitespace
    text = ' '.join(text.split())
    return text


def analyze_sentiment(text: str) -> Dict:
    """
    Analyze sentiment of complaint text
    Returns sentiment label and confidence score
    """
    try:
        result = sentiment_analyzer(text[:512])[0]  # Limit to 512 tokens

        # Map to urgency score (negative = more urgent)
        urgency_score = 0
        if result['label'] == 'NEGATIVE':
            urgency_score = result['score'] * 100
        else:
            urgency_score = (1 - result['score']) * 50

        return {
            "sentiment": result['label'].lower(),
            "confidence": round(result['score'], 3),
            "urgency_score": round(urgency_score, 1)
        }
    except Exception as e:
        return {
            "sentiment": "neutral",
            "confidence": 0.5,
            "urgency_score": 50,
            "error": str(e)
        }


def classify_category(text: str) -> Dict:
    """
    Classify complaint into urban issue categories
    Returns primary category and all matching categories with scores
    """
    text_lower = preprocess_text(text)
    category_scores = {}

    for category, keywords in CATEGORIES.items():
        score = 0
        matched_keywords = []
        for keyword in keywords:
            if keyword in text_lower:
                score += 1
                matched_keywords.append(keyword)

        if score > 0:
            category_scores[category] = {
                "score": score,
                "matched_keywords": matched_keywords
            }

    if not category_scores:
        return {
            "primary_category": "other",
            "all_categories": {},
            "confidence": 0.0
        }

    # Get primary category (highest score)
    primary = max(category_scores.keys(), key=lambda k: category_scores[k]["score"])
    max_score = category_scores[primary]["score"]

    # Calculate confidence based on keyword matches
    total_keywords = len(CATEGORIES[primary])
    confidence = min(max_score / 3, 1.0)  # Cap at 1.0

    return {
        "primary_category": primary,
        "all_categories": category_scores,
        "confidence": round(confidence, 3)
    }


def extract_location(text: str) -> Dict:
    """
    Extract location mentions from complaint text
    """
    text_lower = text.lower()
    found_locations = []

    for location in LAHORE_LOCATIONS:
        if location in text_lower:
            found_locations.append(location.title())

    # Simple coordinate mapping for demo (in real app, use geocoding API)
    LOCATION_COORDS = {
        "Gulberg": (31.5204, 74.3587),
        "Dha": (31.4697, 74.4044),
        "Model Town": (31.4834, 74.3258),
        "Johar Town": (31.4697, 74.2728),
        "Mall Road": (31.5546, 74.3239),
        "Liberty": (31.5116, 74.3419),
        "Iqbal Town": (31.4904, 74.2891),
        "Garden Town": (31.5028, 74.3130),
    }

    coordinates = None
    if found_locations:
        for loc in found_locations:
            if loc in LOCATION_COORDS:
                coordinates = LOCATION_COORDS[loc]
                break

    return {
        "locations": found_locations,
        "coordinates": coordinates,
        "has_location": len(found_locations) > 0
    }


def analyze_complaint(text: str) -> Dict:
    """
    Main function to analyze a citizen complaint
    Returns comprehensive analysis including sentiment, category, location, and priority
    """
    # Run all analyses
    sentiment = analyze_sentiment(text)
    category = classify_category(text)
    location = extract_location(text)

    # Calculate overall priority score (0-100)
    # Higher = more urgent
    priority_score = (
        sentiment["urgency_score"] * 0.4 +
        category["confidence"] * 30 +
        (20 if location["has_location"] else 0) +
        (10 if category["primary_category"] == "pedestrian_safety" else 0)
    )

    # Determine priority level
    if priority_score >= 70:
        priority_level = "high"
    elif priority_score >= 40:
        priority_level = "medium"
    else:
        priority_level = "low"

    return {
        "original_text": text,
        "processed_text": preprocess_text(text),
        "sentiment": sentiment,
        "category": category,
        "location": location,
        "priority": {
            "score": round(priority_score, 1),
            "level": priority_level
        }
    }


def batch_analyze(complaints: List[str]) -> List[Dict]:
    """
    Analyze multiple complaints at once
    """
    return [analyze_complaint(text) for text in complaints]


def get_category_summary(analyses: List[Dict]) -> Dict:
    """
    Generate summary statistics from analyzed complaints
    """
    category_counts = {}
    sentiment_counts = {"positive": 0, "negative": 0, "neutral": 0}
    priority_counts = {"high": 0, "medium": 0, "low": 0}
    location_counts = {}

    for analysis in analyses:
        # Count categories
        cat = analysis["category"]["primary_category"]
        category_counts[cat] = category_counts.get(cat, 0) + 1

        # Count sentiments
        sent = analysis["sentiment"]["sentiment"]
        if sent in sentiment_counts:
            sentiment_counts[sent] += 1

        # Count priorities
        pri = analysis["priority"]["level"]
        priority_counts[pri] += 1

        # Count locations
        for loc in analysis["location"]["locations"]:
            location_counts[loc] = location_counts.get(loc, 0) + 1

    return {
        "total_complaints": len(analyses),
        "by_category": category_counts,
        "by_sentiment": sentiment_counts,
        "by_priority": priority_counts,
        "by_location": location_counts,
        "top_locations": sorted(location_counts.items(), key=lambda x: x[1], reverse=True)[:5]
    }


# Example usage
if __name__ == "__main__":
    sample_complaints = [
        "The traffic signal at Gulberg Main Boulevard has been broken for weeks. Cars are stuck for hours!",
        "There's a huge pothole on MM Alam Road near the McDonald's. Very dangerous for motorcycles.",
        "The Orange Line metro station at Anarkali needs better wheelchair access. My elderly mother cannot use it.",
        "Illegal parking on Liberty Market roads is blocking traffic flow. Police should take action.",
        "The pedestrian crossing near Data Darbar is extremely unsafe. Need a footbridge urgently!"
    ]

    print("=" * 60)
    print("CITIZEN VOICE - NLP Analysis Demo")
    print("=" * 60)

    analyses = []
    for i, complaint in enumerate(sample_complaints, 1):
        print(f"\n--- Complaint #{i} ---")
        print(f"Text: {complaint[:80]}...")

        result = analyze_complaint(complaint)
        analyses.append(result)

        print(f"Category: {result['category']['primary_category']}")
        print(f"Sentiment: {result['sentiment']['sentiment']} ({result['sentiment']['confidence']:.2f})")
        print(f"Location: {result['location']['locations'] or 'Not specified'}")
        print(f"Priority: {result['priority']['level']} ({result['priority']['score']})")

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    summary = get_category_summary(analyses)
    print(f"Total Complaints: {summary['total_complaints']}")
    print(f"By Category: {summary['by_category']}")
    print(f"By Priority: {summary['by_priority']}")
    print(f"Top Locations: {summary['top_locations']}")
