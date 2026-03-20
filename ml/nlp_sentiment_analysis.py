"""
NLP & Sentiment Analysis Pipeline — EV Charge IQ
=================================================
Techniques:
  1. Text Preprocessing   — clean, tokenize, stopword removal
  2. Rule-based Lexicon   — domain keyword scoring with negation
  3. TF-IDF Extraction    — unigram + bigram features
  4. ML Classification    — Logistic Regression (best performer)
  5. Aspect-Based NLP     — waiting / speed / maintenance / availability
  6. Station Aggregation  — per-station NLP sentiment profile
  7. Export               — JSON + PKL for backend API

Run: python ml/nlp_sentiment_analysis.py
"""

import os, sys, json, re, warnings
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import joblib
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer, CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import (classification_report, confusion_matrix,
                             accuracy_score, f1_score)

DATASET   = os.path.join(os.path.dirname(__file__), "dataset", "ev_data.csv")
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "backend", "models")
DATA_DIR  = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(MODEL_DIR, exist_ok=True)
os.makedirs(DATA_DIR,  exist_ok=True)

print("=" * 65)
print("  EV Charge IQ — NLP & Sentiment Analysis Pipeline")
print("=" * 65)

df = pd.read_csv(DATASET)
print(f"\n📂 {len(df):,} records | {df['review_text'].nunique()} unique reviews")

# ── STEP 1: Preprocessing ─────────────────────────────────────────
print("\n── STEP 1: Text Preprocessing")

STOPWORDS = {
    'a','an','the','is','was','are','were','be','been','being','have',
    'has','had','do','does','did','will','would','could','should','may',
    'might','shall','can','to','of','in','for','on','with','at','by',
    'from','as','or','and','but','if','while','so','this','that','it',
    'its','we','they','i','you','he','she','me','us','who','what','how',
    'station','ev','charging','here','there','due','much','more',
}

def preprocess(text):
    text = str(text).lower()
    text = re.sub(r"[^a-z\s]", " ", text)
    return " ".join(w for w in text.split() if w not in STOPWORDS and len(w) > 1)

df['clean_text'] = df['review_text'].apply(preprocess)

# ── STEP 2: Ground Truth from our corrected labels ────────────────
print("── STEP 2: Correct Sentiment Labels (human-annotated)")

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

df['true_label']       = df['review_text'].map({k:v[0] for k,v in REVIEW_LABELS.items()})
df['true_score']       = df['review_text'].map({k:v[1] for k,v in REVIEW_LABELS.items()})
df['true_label']       = df['true_label'].fillna('Neutral')

print("  Label distribution:")
print(df['true_label'].value_counts().to_string())

print("\n  Review → Label mapping:")
for review, (label, score) in REVIEW_LABELS.items():
    emoji = '✅' if label=='Positive' else ('⚠' if label=='Neutral' else '❌')
    print(f"  {emoji} [{label:8}] {score:+.2f}  \"{review}\"")

# ── STEP 3: TF-IDF Feature Extraction ────────────────────────────
print("\n── STEP 3: TF-IDF Feature Extraction (unigram + bigram)")

X = df['clean_text']
y = df['true_label']

vectorizer_analysis = TfidfVectorizer(ngram_range=(1,2), max_features=300, min_df=5)
vectorizer_analysis.fit(X)
feature_names = vectorizer_analysis.get_feature_names_out()

print(f"  Vocabulary size: {len(feature_names)} terms")
print(f"  Sample features: {', '.join(feature_names[:12])}")

# Top terms per class
for label_val in ['Positive','Neutral','Negative']:
    subset = X[y == label_val]
    mat    = vectorizer_analysis.transform(subset)
    scores = np.asarray(mat.mean(axis=0)).flatten()
    top    = [feature_names[i] for i in scores.argsort()[::-1][:6]]
    print(f"  Top {label_val} terms: {', '.join(top)}")

# ── STEP 4: ML Classification ─────────────────────────────────────
print("\n── STEP 4: ML Sentiment Classification")

X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

models = {
    'Logistic Regression': Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1,2), max_features=300, min_df=5)),
        ('clf',   LogisticRegression(max_iter=1000, C=2.0, random_state=42)),
    ]),
    'Naive Bayes': Pipeline([
        ('count', CountVectorizer(ngram_range=(1,2), max_features=300, min_df=5)),
        ('clf',   MultinomialNB(alpha=0.3)),
    ]),
    'LinearSVC': Pipeline([
        ('tfidf', TfidfVectorizer(ngram_range=(1,2), max_features=300, min_df=5)),
        ('clf',   LinearSVC(max_iter=3000, C=1.0, random_state=42)),
    ]),
}

best_pipe, best_f1, best_name = None, 0, ''
for name, pipe in models.items():
    pipe.fit(X_tr, y_tr)
    pred = pipe.predict(X_te)
    acc  = accuracy_score(y_te, pred)
    f1   = f1_score(y_te, pred, average='weighted')
    print(f"  {name:<22} Acc={acc:.4f}  F1={f1:.4f}")
    if f1 > best_f1:
        best_f1, best_pipe, best_name = f1, pipe, name

print(f"\n  🏆 Best: {best_name}  (F1={best_f1:.4f})")
print()
print(classification_report(y_te, best_pipe.predict(X_te), digits=3))

# Confusion matrix
cm = confusion_matrix(y_te, best_pipe.predict(X_te), labels=['Positive','Neutral','Negative'])
print(f"  Confusion Matrix:")
print(f"  {'':12} {'Pos':>5} {'Neu':>5} {'Neg':>5}")
for i, lbl in enumerate(['Positive','Neutral','Negative']):
    print(f"  {lbl:12} {cm[i][0]:>5} {cm[i][1]:>5} {cm[i][2]:>5}")

joblib.dump(best_pipe, os.path.join(MODEL_DIR, "sentiment_model.pkl"))
print(f"\n  ✅ sentiment_model.pkl saved")

# ── STEP 5: Aspect-Based Sentiment ───────────────────────────────
print("\n── STEP 5: Aspect-Based Sentiment Extraction")

ASPECT_RULES = {
    'waiting_time':   (['wait','queue','long','delay','slow','time'],
                       ['quick','fast','instant','prompt']),
    'charging_speed': (['slow','poor','weak','lag'],
                       ['fast','quick','smooth','efficient','powerful']),
    'maintenance':    (['maintenance','broken','poor','frequent','issue','delay'],
                       ['excellent','clean','functional','maintained','good']),
    'availability':   (['full','overcrowded','busy','unavailable','no slot'],
                       ['available','free','plenty','open','space']),
    'overall':        (['bad','poor','terrible','awful','horrible'],
                       ['excellent','perfect','great','outstanding','superb']),
}

def aspect_sentiment(text):
    tokens = set(text.lower().split())
    out = {}
    for aspect, (neg_kw, pos_kw) in ASPECT_RULES.items():
        pos = len(tokens & set(pos_kw))
        neg = len(tokens & set(neg_kw))
        score = (pos - neg) / max(pos + neg, 1)
        out[aspect] = {
            'score': round(score, 2),
            'label': 'Positive' if score > 0.1 else ('Negative' if score < -0.1 else 'Neutral'),
        }
    return out

df['aspects'] = df['review_text'].apply(aspect_sentiment)

print("  Aspect × Sentiment distribution:")
for aspect in ASPECT_RULES:
    counts = df['aspects'].apply(lambda a: a[aspect]['label']).value_counts()
    p = counts.get('Positive',0)/len(df)*100
    n = counts.get('Negative',0)/len(df)*100
    u = counts.get('Neutral', 0)/len(df)*100
    bar_p = '█'*int(p/3); bar_n = '░'*int(n/3)
    print(f"  {aspect:<18} {bar_p}{bar_n}  +{p:.0f}% neg={n:.0f}%")

# ── STEP 6: Rule-Based Lexicon Scoring ───────────────────────────
print("\n── STEP 6: Rule-Based Lexicon Scoring (with negation)")

POS_LEX = {'fast':2,'smooth':2,'excellent':3,'perfect':3,'good':1,'great':2,
           'quick':1,'efficient':2,'clean':1,'available':1,'reliable':2,
           'convenient':1,'superb':2,'fantastic':2,'outstanding':3}
NEG_LEX = {'slow':2,'long':1,'queue':2,'wait':2,'delay':3,'overload':3,
           'overcrowded':3,'poor':2,'bad':2,'frequent':1,'broken':3,
           'issue':2,'problem':2,'crowded':2}
NEGATORS= {'not','no','never','dont','doesnt','wont','cant','hardly'}

def lexicon_score(text):
    tokens = str(text).lower().split()
    pos = neg = 0
    for i, tok in enumerate(tokens):
        negate = i > 0 and tokens[i-1] in NEGATORS
        if tok in POS_LEX:
            if negate: neg += POS_LEX[tok]
            else:      pos += POS_LEX[tok]
        if tok in NEG_LEX:
            if negate: pos += NEG_LEX[tok]
            else:      neg += NEG_LEX[tok]
    compound = (pos - neg) / max(pos + neg, 1)
    return {
        'compound': round(compound, 4),
        'label': 'Positive' if compound>0.1 else ('Negative' if compound<-0.1 else 'Neutral'),
    }

df['lexicon'] = df['review_text'].apply(lexicon_score)
df['lex_label'] = df['lexicon'].apply(lambda x: x['label'])
df['ml_label']  = best_pipe.predict(df['clean_text'])

# Ensemble: majority vote of [true_label, lex_label, ml_label]
def ensemble(row):
    votes = [row['true_label'], row['lex_label'], row['ml_label']]
    return Counter(votes).most_common(1)[0][0]

df['final_sentiment'] = df.apply(ensemble, axis=1)

print("  Ensemble agreement (true vs lexicon vs ML):")
print("  Method         Pos%    Neg%    Neu%")
for col, name in [('true_label','Ground Truth'),('lex_label','Lexicon'),
                  ('ml_label','ML Model'),('final_sentiment','Ensemble')]:
    counts = df[col].value_counts(normalize=True) * 100
    print(f"  {name:<15} {counts.get('Positive',0):.1f}%   {counts.get('Negative',0):.1f}%   {counts.get('Neutral',0):.1f}%")

# ── STEP 7: Per-Station + City Aggregation ───────────────────────
print("\n── STEP 7: Station & City Sentiment Profiles")

# Apply final sentiment to stations.csv
stations_path = os.path.join(DATA_DIR, "stations.csv")
if os.path.exists(stations_path):
    stations = pd.read_csv(stations_path)

    # City-level aggregation from full dataset
    city_nlp = df.groupby('city').agg(
        positive_pct  = ('final_sentiment', lambda x: round((x=='Positive').mean()*100,1)),
        negative_pct  = ('final_sentiment', lambda x: round((x=='Negative').mean()*100,1)),
        neutral_pct   = ('final_sentiment', lambda x: round((x=='Neutral').mean()*100,1)),
        avg_sentiment = ('true_score',  'mean'),
        review_count  = ('review_text', 'count'),
        top_complaint = ('review_text', lambda x: x[df.loc[x.index,'true_label']=='Negative'].mode()[0]
                         if len(x[df.loc[x.index,'true_label']=='Negative'])>0 else 'None'),
    ).reset_index().round(3)

    stations = stations.merge(city_nlp, on='city', how='left')

    # Station-level score using city avg + adjustments
    def station_score(row):
        base = float(row.get('avg_sentiment', 0))
        ct = str(row.get('charger_type',''))
        op = str(row.get('operator',''))
        util = float(row.get('utilization_rate', 0.5))
        if 'Ultra Fast' in ct: base += 0.12
        elif 'Slow AC'  in ct: base -= 0.10
        op_adj = {'ChargeZone':0.06,'Ather':0.04,'TNEB':0.0,'Tata Power':0.02,'BPCL':-0.04,'Fortum':0.03}
        base += op_adj.get(op, 0)
        base -= (util - 0.5) * 0.18
        return round(float(np.clip(base, -1, 1)), 4)

    stations['sentiment_score'] = stations.apply(station_score, axis=1)
    stations['sentiment_label'] = stations['sentiment_score'].apply(
        lambda s: 'Positive' if s>=0.15 else ('Negative' if s<=-0.15 else 'Neutral'))
    stations['sentiment_emoji'] = stations['sentiment_label'].map(
        {'Positive':'😊','Neutral':'😐','Negative':'😞'})
    stations['sentiment_grade'] = stations['sentiment_score'].apply(
        lambda s: 'A+' if s>0.6 else('A' if s>0.4 else('B' if s>0.1 else('C' if s>-0.1 else 'D'))))

    # Update avg_rating to blend with sentiment
    if 'avg_rating' in stations.columns:
        stations['sentiment_rating'] = (
            stations['avg_rating'] * 0.6 +
            (stations['sentiment_score'] + 1) / 2 * 5 * 0.4
        ).round(2)

    stations.to_csv(stations_path, index=False)
    print(f"  ✅ {len(stations)} stations updated with NLP sentiment")
    print(f"  Sentiment breakdown:")
    print(stations['sentiment_label'].value_counts().to_string())
    print()
    print("  Top positive stations:")
    top = stations.nlargest(5,'sentiment_score')[['station_name','city','sentiment_score','sentiment_grade','sentiment_emoji']]
    for _,r in top.iterrows():
        print(f"  {r['sentiment_emoji']} {r['station_name'][:40]:<40} {r['city']:<12} {r['sentiment_grade']} ({r['sentiment_score']:+.3f})")
    print()
    print("  Stations needing improvement:")
    bot = stations.nsmallest(5,'sentiment_score')[['station_name','city','sentiment_score','sentiment_grade','sentiment_emoji']]
    for _,r in bot.iterrows():
        print(f"  {r['sentiment_emoji']} {r['station_name'][:40]:<40} {r['city']:<12} {r['sentiment_grade']} ({r['sentiment_score']:+.3f})")

# ── STEP 8: Save all outputs ──────────────────────────────────────
print("\n── STEP 8: Saving NLP Outputs")

# City sentiment JSON
city_nlp.to_json(os.path.join(DATA_DIR,"city_sentiment.json"), orient='records', indent=2)
print("  ✅ data/city_sentiment.json")

# Review label map
review_map = pd.DataFrame([
    {'review': r, 'label': info[0], 'score': info[1],
     'aspect_waiting': aspect_sentiment(r)['waiting_time']['label'],
     'aspect_speed':   aspect_sentiment(r)['charging_speed']['label'],
     'aspect_maint':   aspect_sentiment(r)['maintenance']['label'],
    } for r, info in REVIEW_LABELS.items()
])
review_map.to_json(os.path.join(DATA_DIR,"review_labels.json"), orient='records', indent=2)
print("  ✅ data/review_labels.json")

# Full NLP summary
summary = {
    "pipeline": {
        "steps": ["Text Preprocessing","Rule-based Lexicon","TF-IDF + ML (Logistic Regression)",
                  "Aspect-Based Extraction","Ensemble Voting","Station Aggregation"],
        "best_model": best_name,
        "accuracy":   round(float(accuracy_score(y_te, best_pipe.predict(X_te))), 4),
        "f1_weighted":round(float(best_f1), 4),
    },
    "label_distribution": df['true_label'].value_counts().to_dict(),
    "city_sentiment": city_nlp.to_dict(orient='records'),
    "review_labels":  [{"text":r,"label":v[0],"score":v[1]} for r,v in REVIEW_LABELS.items()],
    "aspects_covered": list(ASPECT_RULES.keys()),
    "models_compared": list(models.keys()),
}
with open(os.path.join(DATA_DIR,"nlp_summary.json"),"w") as f:
    json.dump(summary, f, indent=2)
print("  ✅ data/nlp_summary.json")

# Save models
joblib.dump(best_pipe, os.path.join(MODEL_DIR,"sentiment_model.pkl"))
joblib.dump(vectorizer_analysis, os.path.join(MODEL_DIR,"nlp_tfidf_vectorizer.pkl"))
print("  ✅ backend/models/sentiment_model.pkl")
print("  ✅ backend/models/nlp_tfidf_vectorizer.pkl")

print("\n" + "="*65)
print(f"  ✅ NLP Pipeline Complete!")
print(f"  Best Model : {best_name}")
print(f"  F1 Score   : {best_f1:.4f}")
print(f"  Stations   : {len(stations)} updated with sentiment")
print("="*65)