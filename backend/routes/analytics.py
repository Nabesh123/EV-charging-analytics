from flask import Blueprint, jsonify
from backend.services.analytics_service import get_infrastructure_insights, get_hourly_demand, get_city_stats

analytics_bp = Blueprint("analytics", __name__)

@analytics_bp.route("/analytics/insights", methods=["GET"])
def insights():
    return jsonify(get_infrastructure_insights())

@analytics_bp.route("/analytics/hourly", methods=["GET"])
def hourly():
    return jsonify(get_hourly_demand())

@analytics_bp.route("/analytics/cities", methods=["GET"])
def cities():
    return jsonify(get_city_stats())
