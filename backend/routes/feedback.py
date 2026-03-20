import json, os
from flask import Blueprint, request, jsonify

feedback_bp = Blueprint("feedback", __name__)
FEEDBACK_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "data", "feedback.json")

def _load():
    if os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE) as f:
            return json.load(f)
    return []

def _save(data):
    with open(FEEDBACK_FILE, "w") as f:
        json.dump(data, f, indent=2)

@feedback_bp.route("/feedback", methods=["POST"])
def submit():
    body = request.get_json(force=True)
    entries = _load()
    entries.append(body)
    _save(entries)
    return jsonify({"status": "ok", "count": len(entries)})

@feedback_bp.route("/feedback", methods=["GET"])
def get_all():
    return jsonify(_load())
