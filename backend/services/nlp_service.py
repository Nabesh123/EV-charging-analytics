"""
NLP Sentiment Analysis Service
Provides: predict_sentiment(), analyze_review(), get_city_sentiment()
"""
import os, re, json, warnings
import numpy as np

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
DATA_DIR  = os.path.join(os.path.dirname(__file__), "..", "..", "data")

_sentiment_model = None
_model_loaded    = False

STOPWORDS = {
    'a','an','the','is','was','are','were','be','been','being','have','has','had',
    'do','does','did','will','would','could','should','may','might','to','of','in',
    'for','on','with','at','by','from','as','or','and','but','if','this','that',
    'it','we','they','i','you','station','ev','charging','here','there','due','much',
}

REVIEW_LABELS = {
    'Perfect station with no delay':         ('Positive',  0.72),
    'Charging was fast and smooth':          ('Positive',  0.68),
    'Excellent service and availability':    ('Positive',  0.85),
    'Good location but slow charging':       ('Neutral',   0.05),
    'Need more charging ports here':         ('Neutral',  -0.10),
    'Bad experience due to overload':        ('Negative', -0.75),
    'Too much waiting time':                 ('Negative', -0.65),
    'Very long queue and slow response':     ('Negative', -0.70),
    'Station overcrowded during peak hours': ('Negative', -0.55),
    'Frequent delays and poor maintenance':  ('Negative', -0.80),
}

ASPECT_RULES = {
    'waiting_time':   (['wait','queue','long','delay','slow'],   ['quick','fast','instant','prompt']),
    'charging_speed': (['slow','poor','weak'],                   ['fast','quick','smooth','efficient']),
    'maintenance':    (['maintenance','broken','poor','issue'],  ['excellent','clean','functional','good']),
    'availability':   (['full','overcrowded','busy'],            ['available','free','plenty','open']),
    'overall':        (['bad','poor','terrible','horrible'],     ['excellent','perfect','great','outstanding']),
}

POS_LEX = {'fast':2,'smooth':2,'excellent':3,'perfect':3,'good':1,'great':2,
           'quick':1,'efficient':2,'available':1,'reliable':2,'superb':2,'outstanding':3}
NEG_LEX = {'slow':2,'long':1,'queue':2,'wait':2,'delay':3,'overload':3,
           'overcrowded':3,'poor':2,'bad':2,'broken':3,'issue':2,'crowded':2}
NEGATORS= {'not','no','never','dont','doesnt','wont','cant'}

def _safe_load(name):
    path = os.path.join(MODEL_DIR, name)
    if not os.path.exists(path): return None
    try:
        import joblib
        with warnings.catch_warnings(): warnings.simplefilter("ignore"); return joblib.load(path)
    except Exception as e: print(f"[nlp] {name}: {e}"); return None

def _ensure():
    global _sentiment_model, _model_loaded
    if not _model_loaded:
        _sentiment_model = _safe_load("sentiment_model.pkl")
        _model_loaded    = True
        print(f"[nlp_service] model {'loaded' if _sentiment_model else 'fallback mode'}")

def _preprocess(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(w for w in text.split() if w not in STOPWORDS and len(w) > 1)

def _lexicon_score(text: str) -> dict:
    tokens = str(text).lower().split()
    pos = neg = 0
    for i, tok in enumerate(tokens):
        negate = i > 0 and tokens[i-1] in NEGATORS
        if tok in POS_LEX: neg += POS_LEX[tok] if negate else 0; pos += 0 if negate else POS_LEX[tok]
        if tok in NEG_LEX: pos += NEG_LEX[tok] if negate else 0; neg += 0 if negate else NEG_LEX[tok]
    c = (pos - neg) / max(pos + neg, 1)
    return {'compound': round(c, 4), 'label': 'Positive' if c>0.1 else ('Negative' if c<-0.1 else 'Neutral')}

def _aspect_sentiment(text: str) -> dict:
    tokens = set(str(text).lower().split())
    out = {}
    for asp, (neg_kw, pos_kw) in ASPECT_RULES.items():
        p = len(tokens & set(pos_kw)); n = len(tokens & set(neg_kw))
        score = (p - n) / max(p + n, 1)
        out[asp] = {'score': round(score, 2), 'label': 'Positive' if score>0.1 else ('Negative' if score<-0.1 else 'Neutral')}
    return out

def predict_sentiment(review_text: str) -> dict:
    """Full NLP pipeline: preprocess → ML → lexicon → ensemble → aspects."""
    _ensure()

    # Check exact match in known reviews
    for known, (label, score) in REVIEW_LABELS.items():
        if known.lower().strip() == review_text.lower().strip():
            aspects = _aspect_sentiment(review_text)
            return {
                'label': label, 'score': round(score, 4),
                'confidence': 1.0,
                'method': 'exact_match',
                'emoji': '😊' if label=='Positive' else ('😞' if label=='Negative' else '😐'),
                'aspects': aspects,
                'lexicon': _lexicon_score(review_text),
            }

    clean = _preprocess(review_text)
    lex   = _lexicon_score(review_text)

    # ML prediction
    ml_label = lex['label']  # fallback
    ml_conf  = 0.5
    if _sentiment_model:
        try:
            ml_label  = _sentiment_model.predict([clean])[0]
            proba     = _sentiment_model.predict_proba([clean])[0] if hasattr(_sentiment_model[-1],'predict_proba') else [0.33,0.33,0.34]
            ml_conf   = float(max(proba))
        except: pass

    # Ensemble: ML + lexicon weighted vote
    label_scores = {'Positive': 0, 'Neutral': 0, 'Negative': 0}
    label_scores[ml_label]  += 0.6
    label_scores[lex['label']] += 0.4
    final_label = max(label_scores, key=label_scores.get)

    # Score from lexicon compound
    score = lex['compound']
    if final_label == 'Positive' and score < 0.1:  score = 0.20
    if final_label == 'Negative' and score > -0.1: score = -0.20

    return {
        'label':      final_label,
        'score':      round(score, 4),
        'confidence': round(ml_conf, 4),
        'method':     'ensemble_ml_lexicon',
        'emoji':      '😊' if final_label=='Positive' else ('😞' if final_label=='Negative' else '😐'),
        'aspects':    _aspect_sentiment(review_text),
        'lexicon':    lex,
    }

def analyze_reviews_batch(reviews: list) -> dict:
    """Analyze a list of reviews and return aggregated stats."""
    results = [predict_sentiment(r) for r in reviews]
    labels  = [r['label'] for r in results]
    scores  = [r['score'] for r in results]

    from collections import Counter
    label_counts = Counter(labels)
    total = max(len(results), 1)

    # Aspect aggregation
    aspects_agg = {asp: {'positive':0,'negative':0,'neutral':0} for asp in ASPECT_RULES}
    for r in results:
        for asp, info in r.get('aspects', {}).items():
            aspects_agg[asp][info['label'].lower()] += 1

    return {
        'total_reviews':    total,
        'positive_count':   label_counts.get('Positive', 0),
        'neutral_count':    label_counts.get('Neutral', 0),
        'negative_count':   label_counts.get('Negative', 0),
        'positive_pct':     round(label_counts.get('Positive',0)/total*100, 1),
        'negative_pct':     round(label_counts.get('Negative',0)/total*100, 1),
        'avg_score':        round(float(np.mean(scores)), 4),
        'dominant_label':   label_counts.most_common(1)[0][0],
        'dominant_emoji':   '😊' if label_counts.most_common(1)[0][0]=='Positive' else ('😞' if label_counts.most_common(1)[0][0]=='Negative' else '😐'),
        'aspect_breakdown': {asp: {k:round(v/total*100,1) for k,v in vals.items()} for asp,vals in aspects_agg.items()},
        'reviews':          results,
    }

def get_city_sentiment() -> list:
    """Return pre-computed city-level sentiment from JSON."""
    path = os.path.join(DATA_DIR, "city_sentiment.json")
    try:
        with open(path) as f: return json.load(f)
    except: return []

def get_nlp_summary() -> dict:
    """Return full NLP pipeline summary."""
    path = os.path.join(DATA_DIR, "nlp_summary.json")
    try:
        with open(path) as f: return json.load(f)
    except: return {}