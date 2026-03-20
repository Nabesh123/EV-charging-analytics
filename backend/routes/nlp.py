"""NLP Sentiment Analysis API Routes"""
from flask import Blueprint, request, jsonify
from backend.services.nlp_service import (
    predict_sentiment, analyze_reviews_batch,
    get_city_sentiment, get_nlp_summary, REVIEW_LABELS
)

nlp_bp = Blueprint("nlp", __name__)

@nlp_bp.route("/nlp/predict", methods=["POST"])
def predict():
    """Analyze sentiment of a single review text."""
    data   = request.get_json(force=True)
    review = str(data.get("review", "")).strip()
    if not review:
        return jsonify({"error": "review text required"}), 400
    result = predict_sentiment(review)
    return jsonify(result)

@nlp_bp.route("/nlp/batch", methods=["POST"])
def batch():
    """Analyze a list of reviews and return aggregated stats."""
    data    = request.get_json(force=True)
    reviews = data.get("reviews", [])
    if not reviews:
        return jsonify({"error": "reviews list required"}), 400
    result = analyze_reviews_batch(reviews)
    return jsonify(result)

@nlp_bp.route("/nlp/cities", methods=["GET"])
def cities():
    """Return city-level sentiment summary."""
    return jsonify(get_city_sentiment())

@nlp_bp.route("/nlp/summary", methods=["GET"])
def summary():
    """Return full NLP pipeline summary and model info."""
    return jsonify(get_nlp_summary())

@nlp_bp.route("/nlp/reviews", methods=["GET"])
def reviews():
    """Return all known review texts with their labels."""
    result = [
        {"text": text, "label": info[0], "score": info[1],
         "emoji": '😊' if info[0]=='Positive' else ('😞' if info[0]=='Negative' else '😐')}
        for text, info in REVIEW_LABELS.items()
    ]
    return jsonify(result)