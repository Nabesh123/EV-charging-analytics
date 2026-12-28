"""
EV Charging Analytics — Flask Backend
Run: python backend/app.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, jsonify
from flask_cors import CORS

from backend.routes.predict import predict_bp
from backend.routes.recommend import recommend_bp
from backend.routes.feedback import feedback_bp
from backend.routes.analytics import analytics_bp
from backend.routes.nlp import nlp_bp

app = Flask(__name__)

CORS(app, resources={
    r"/api/*": {
        "origins": [
            "https://ev-charge-iq-frontend.onrender.com"
        ]
    }
})

# Register blueprints under /api
for bp in [predict_bp, recommend_bp, feedback_bp, analytics_bp, nlp_bp]:
    app.register_blueprint(bp, url_prefix="/api")

@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "service": "EV Charging Analytics API"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
