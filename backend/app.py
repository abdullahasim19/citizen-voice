"""
Citizen Voice - Flask API
AI-Powered Urban Feedback Analysis Platform
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import json
from nlp_processor import analyze_complaint, batch_analyze, get_category_summary

app = Flask(__name__)
CORS(app)

# In-memory storage for demo (use PostgreSQL in production)
complaints_db = []


@app.route('/')
def index():
    return jsonify({
        "name": "Citizen Voice API",
        "description": "AI-Powered Urban Feedback Analysis Platform",
        "version": "1.0.0",
        "endpoints": {
            "POST /api/complaints": "Submit a new complaint",
            "GET /api/complaints": "Get all complaints",
            "GET /api/complaints/<id>": "Get specific complaint",
            "POST /api/analyze": "Analyze text without storing",
            "GET /api/stats": "Get statistics summary",
            "GET /api/heatmap": "Get heatmap data"
        }
    })


@app.route('/api/complaints', methods=['POST'])
def submit_complaint():
    """Submit a new citizen complaint for analysis"""
    data = request.get_json()

    if not data or 'text' not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    text = data['text'].strip()
    if len(text) < 10:
        return jsonify({"error": "Complaint text too short (min 10 characters)"}), 400

    # Analyze the complaint
    analysis = analyze_complaint(text)

    # Create complaint record
    complaint = {
        "id": len(complaints_db) + 1,
        "text": text,
        "analysis": analysis,
        "submitted_at": datetime.now().isoformat(),
        "status": "pending",
        "source": data.get("source", "web"),
        "user_location": data.get("user_location", None)
    }

    complaints_db.append(complaint)

    return jsonify({
        "success": True,
        "complaint": complaint
    }), 201


@app.route('/api/complaints', methods=['GET'])
def get_complaints():
    """Get all complaints with optional filters"""
    # Query parameters
    category = request.args.get('category')
    priority = request.args.get('priority')
    location = request.args.get('location')
    limit = request.args.get('limit', 50, type=int)

    filtered = complaints_db.copy()

    # Apply filters
    if category:
        filtered = [c for c in filtered
                   if c['analysis']['category']['primary_category'] == category]

    if priority:
        filtered = [c for c in filtered
                   if c['analysis']['priority']['level'] == priority]

    if location:
        filtered = [c for c in filtered
                   if location.lower() in [l.lower() for l in c['analysis']['location']['locations']]]

    # Sort by priority score (highest first)
    filtered.sort(key=lambda x: x['analysis']['priority']['score'], reverse=True)

    return jsonify({
        "total": len(filtered),
        "complaints": filtered[:limit]
    })


@app.route('/api/complaints/<int:complaint_id>', methods=['GET'])
def get_complaint(complaint_id):
    """Get a specific complaint by ID"""
    for complaint in complaints_db:
        if complaint['id'] == complaint_id:
            return jsonify(complaint)

    return jsonify({"error": "Complaint not found"}), 404


@app.route('/api/analyze', methods=['POST'])
def analyze_text():
    """Analyze text without storing (for testing)"""
    data = request.get_json()

    if not data or 'text' not in data:
        return jsonify({"error": "Missing 'text' field"}), 400

    text = data['text'].strip()
    analysis = analyze_complaint(text)

    return jsonify(analysis)


@app.route('/api/batch-analyze', methods=['POST'])
def batch_analyze_texts():
    """Analyze multiple texts at once"""
    data = request.get_json()

    if not data or 'texts' not in data:
        return jsonify({"error": "Missing 'texts' field (array)"}), 400

    texts = data['texts']
    if not isinstance(texts, list):
        return jsonify({"error": "'texts' must be an array"}), 400

    analyses = batch_analyze(texts)

    return jsonify({
        "count": len(analyses),
        "analyses": analyses
    })


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get statistics summary of all complaints"""
    if not complaints_db:
        return jsonify({
            "total_complaints": 0,
            "message": "No complaints submitted yet"
        })

    analyses = [c['analysis'] for c in complaints_db]
    summary = get_category_summary(analyses)

    # Add time-based stats
    summary["latest_complaint"] = complaints_db[-1]["submitted_at"] if complaints_db else None

    return jsonify(summary)


@app.route('/api/heatmap', methods=['GET'])
def get_heatmap():
    """Get data for complaint heatmap visualization"""
    heatmap_data = []

    # Lahore coordinates mapping
    LOCATION_COORDS = {
        "Gulberg": {"lat": 31.5204, "lng": 74.3587},
        "Dha": {"lat": 31.4697, "lng": 74.4044},
        "Model Town": {"lat": 31.4834, "lng": 74.3258},
        "Johar Town": {"lat": 31.4697, "lng": 74.2728},
        "Mall Road": {"lat": 31.5546, "lng": 74.3239},
        "Liberty": {"lat": 31.5116, "lng": 74.3419},
        "Iqbal Town": {"lat": 31.4904, "lng": 74.2891},
        "Garden Town": {"lat": 31.5028, "lng": 74.3130},
        "Faisal Town": {"lat": 31.4789, "lng": 74.3012},
        "Township": {"lat": 31.4512, "lng": 74.3156},
        "Cantt": {"lat": 31.5497, "lng": 74.3436},
        "Anarkali": {"lat": 31.5685, "lng": 74.3105},
        "Data Darbar": {"lat": 31.5770, "lng": 74.3076},
    }

    location_complaints = {}

    for complaint in complaints_db:
        locations = complaint['analysis']['location']['locations']
        priority = complaint['analysis']['priority']['score']
        category = complaint['analysis']['category']['primary_category']

        for loc in locations:
            if loc not in location_complaints:
                location_complaints[loc] = {
                    "count": 0,
                    "total_priority": 0,
                    "categories": {}
                }
            location_complaints[loc]["count"] += 1
            location_complaints[loc]["total_priority"] += priority
            location_complaints[loc]["categories"][category] = \
                location_complaints[loc]["categories"].get(category, 0) + 1

    for loc, data in location_complaints.items():
        if loc in LOCATION_COORDS:
            heatmap_data.append({
                "location": loc,
                "coordinates": LOCATION_COORDS[loc],
                "complaint_count": data["count"],
                "avg_priority": round(data["total_priority"] / data["count"], 1),
                "top_category": max(data["categories"].keys(),
                                   key=lambda k: data["categories"][k])
                               if data["categories"] else "other",
                "intensity": min(data["count"] / 5, 1.0)  # Normalize for heatmap
            })

    return jsonify({
        "center": {"lat": 31.5204, "lng": 74.3587},  # Lahore center
        "zoom": 12,
        "data": heatmap_data
    })


@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get available complaint categories"""
    return jsonify({
        "categories": [
            {"id": "traffic", "name": "Traffic & Congestion", "icon": "🚗"},
            {"id": "road_conditions", "name": "Road Conditions", "icon": "🛣️"},
            {"id": "public_transit", "name": "Public Transit", "icon": "🚌"},
            {"id": "pedestrian_safety", "name": "Pedestrian Safety", "icon": "🚶"},
            {"id": "parking", "name": "Parking Issues", "icon": "🅿️"},
            {"id": "other", "name": "Other", "icon": "📋"}
        ]
    })


@app.route('/api/seed', methods=['POST'])
def seed_data():
    """Seed database with sample complaints for demo"""
    sample_complaints = [
        "The traffic signal at Gulberg Main Boulevard has been broken for weeks. Cars are stuck for hours every morning!",
        "There's a huge pothole on MM Alam Road near McDonald's in Gulberg. Very dangerous for motorcycles.",
        "The Orange Line metro station at Anarkali needs better wheelchair access. My elderly mother cannot use it.",
        "Illegal parking on Liberty Market roads is blocking traffic flow. Police should take action immediately.",
        "The pedestrian crossing near Data Darbar is extremely unsafe. Need a footbridge urgently!",
        "Bus route 21 from Model Town to Mall Road is always late. Sometimes we wait 45 minutes!",
        "The road in DHA Phase 5 near the park has been under construction for 6 months. When will it finish?",
        "Traffic jam at Kalma Chowk is unbearable during evening rush hour. Need better signal timing.",
        "Footpath in Johar Town near UMT is completely encroached by vendors. Pedestrians walk on road.",
        "No proper bus stop in Garden Town. People stand in the middle of the road waiting for buses.",
        "Street lights not working on main road in Iqbal Town. Very unsafe at night.",
        "The metro station at MAO College needs escalator repair. Out of order for 2 weeks.",
        "Double parking on Main Boulevard Gulberg causing traffic chaos every evening.",
        "Need speed breakers near schools in Model Town. Cars drive too fast.",
        "Sewage water flooding the road in Township for past 3 days. Health hazard!"
    ]

    for text in sample_complaints:
        analysis = analyze_complaint(text)
        complaint = {
            "id": len(complaints_db) + 1,
            "text": text,
            "analysis": analysis,
            "submitted_at": datetime.now().isoformat(),
            "status": "pending",
            "source": "seed_data"
        }
        complaints_db.append(complaint)

    return jsonify({
        "success": True,
        "message": f"Seeded {len(sample_complaints)} sample complaints",
        "total_complaints": len(complaints_db)
    })


if __name__ == '__main__':
    print("=" * 50)
    print("CITIZEN VOICE API")
    print("AI-Powered Urban Feedback Analysis")
    print("=" * 50)
    print("\nStarting server on http://localhost:5000")
    print("API Documentation: http://localhost:5000/")
    print("\nTo seed sample data, POST to /api/seed")
    print("=" * 50)

    app.run(debug=True, port=5000)
