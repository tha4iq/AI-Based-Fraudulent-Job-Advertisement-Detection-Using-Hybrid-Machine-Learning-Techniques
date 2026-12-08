"""JobGuard API. Run: python app.py  (serves the website and the API on http://127.0.0.1:5000)"""
import json, os, sqlite3, time
from pathlib import Path
import joblib
from flask import Flask, jsonify, request, send_from_directory
from rules import rule_analysis

BASE = Path(__file__).parent
SITE = BASE.parent
MODEL_PATH, METRICS_PATH, DB_PATH = BASE / "model.joblib", BASE / "metrics.json", BASE / "reports.db"
PAGES = {"index.html", "style.css", "app.js", "config.js"}
ML_POINTS = 40  # the model can add up to this many points to the rule score

app = Flask(__name__)
model = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
metrics = json.loads(METRICS_PATH.read_text()) if METRICS_PATH.exists() else None


def db():
    con = sqlite3.connect(DB_PATH)
    con.execute("CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, level TEXT, snippet TEXT, at REAL)")
    return con


@app.after_request
def cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = os.environ.get("ALLOWED_ORIGIN", "*")
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp


@app.route("/")
def home():
    return send_from_directory(SITE, "index.html")


@app.route("/<path:name>")
def page(name):
    if name in PAGES:
        return send_from_directory(SITE, name)
    return ("Not found", 404)


@app.get("/api/health")
def health():
    return jsonify(model_loaded=model is not None, metrics=metrics)


@app.route("/api/analyze", methods=["POST", "OPTIONS"])
def analyze():
    if request.method == "OPTIONS":
        return ("", 204)
    d = request.get_json(silent=True) or {}
    text = str(d.get("text", "")).strip()[:20000]
    if not text:
        return jsonify(error="text is required"), 400
    score, reasons, ranges, notes = rule_analysis(text, d.get("site", ""), d.get("email", ""), d.get("company", ""))
    ml = {"available": model is not None}
    if model is not None:
        classes = list(model.classes_)
        prob = float(model.predict_proba([text])[0][classes.index(1)])
        ml["probability"] = round(prob, 4)
        score = min(100, score + round(prob * ML_POINTS))
        if prob >= 0.5:
            reasons.insert(0, {"sev": "hi" if prob >= 0.8 else "md", "title": "Wording resembles known fake ads",
                               "why": f"The text model rates this {round(prob * 100)}% fraud-like. This is a statistical estimate, not proof."})
        if metrics and metrics.get("demo_data"):
            notes.append("The model was trained on tiny demo data and is not reliable. Train it on a real dataset.")
    else:
        notes.append("No trained model found, so only rules were used. Run train.py first.")
    level = "high" if score >= 50 else "med" if score >= 25 else "low"
    return jsonify(score=score, level=level, reasons=reasons, ranges=ranges, notes=notes, ml=ml)


@app.route("/api/report", methods=["POST", "OPTIONS"])
def report():
    if request.method == "OPTIONS":
        return ("", 204)
    d = request.get_json(silent=True) or {}
    level = d.get("level") if d.get("level") in ("low", "med", "high") else "low"
    with db() as con:
        con.execute("INSERT INTO reports (level, snippet, at) VALUES (?,?,?)", (level, str(d.get("snippet", ""))[:80], time.time()))
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)))
