import os
import joblib
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from db import get_conn, init_db
from train_model import FEATURES, HERE as BACKEND_DIR

FRONTEND_DIR = os.path.join(BACKEND_DIR, "..", "frontend")
MODEL_PATH = os.path.join(BACKEND_DIR, "model.joblib")

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path="")
CORS(app)
init_db()

if not os.path.exists(MODEL_PATH):
    raise SystemExit("model.joblib not found. Run: python generate_data.py && python train_model.py")
model = joblib.load(MODEL_PATH)

LIMITS = {  # field: (min, max)
    "study_hours": (0, 16), "attendance": (0, 100), "previous_score": (0, 100),
    "assignment_score": (0, 100), "sleep_hours": (0, 16), "extracurricular": (0, 1),
}

def grade_for(score):
    for cutoff, g in [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")]:
        if score >= cutoff:
            return g
    return "F"

def risk_for(score):
    if score >= 70: return "Low"
    if score >= 50: return "Medium"
    return "High"

def suggestions(d):
    tips = []
    if d["attendance"] < 75: tips.append("Attendance is below 75%. Attending more classes is the quickest gain.")
    if d["study_hours"] < 2: tips.append("Study time is under 2 hours a day. Try adding 1 focused hour.")
    if d["assignment_score"] < 60: tips.append("Assignment scores are low. Revisit feedback on past assignments.")
    if d["sleep_hours"] < 6 or d["sleep_hours"] > 9: tips.append("Aim for 7 to 8 hours of sleep.")
    if not tips: tips.append("Current habits look healthy. Keep them steady.")
    return tips

@app.get("/")
def index():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.post("/api/predict")
def predict():
    data = request.get_json(silent=True) or {}
    name, roll = str(data.get("name", "")).strip(), str(data.get("roll_no", "")).strip()
    if not name or not roll:
        return jsonify(error="Name and roll number are required."), 400
    values = {}
    for f in FEATURES:
        try:
            v = float(data.get(f))
        except (TypeError, ValueError):
            return jsonify(error=f"Enter a valid number for {f.replace('_', ' ')}."), 400
        lo, hi = LIMITS[f]
        if not lo <= v <= hi:
            return jsonify(error=f"{f.replace('_', ' ').capitalize()} must be between {lo} and {hi}."), 400
        values[f] = v

    score = float(model.predict(pd.DataFrame([values], columns=FEATURES))[0])
    score = round(min(max(score, 0), 100), 1)
    grade, risk = grade_for(score), risk_for(score)

    with get_conn() as conn:
        conn.execute("INSERT INTO students (roll_no, name) VALUES (?, ?) "
                     "ON CONFLICT(roll_no) DO UPDATE SET name = excluded.name", (roll, name))
        sid = conn.execute("SELECT id FROM students WHERE roll_no = ?", (roll,)).fetchone()["id"]
        conn.execute(
            "INSERT INTO predictions (student_id, study_hours, attendance, previous_score, "
            "assignment_score, sleep_hours, extracurricular, predicted_score, grade, risk) "
            "VALUES (?,?,?,?,?,?,?,?,?,?)",
            (sid, *[values[f] for f in FEATURES], score, grade, risk))

    return jsonify(predicted_score=score, grade=grade, risk=risk, suggestions=suggestions(values))

@app.get("/api/predictions")
def list_predictions():
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT p.id, s.name, s.roll_no, p.predicted_score, p.grade, p.risk, p.created_at "
            "FROM predictions p JOIN students s ON s.id = p.student_id "
            "ORDER BY p.id DESC LIMIT 100").fetchall()
    return jsonify([dict(r) for r in rows])

@app.delete("/api/predictions/<int:pid>")
def delete_prediction(pid):
    with get_conn() as conn:
        conn.execute("DELETE FROM predictions WHERE id = ?", (pid,))
    return jsonify(ok=True)

@app.get("/api/stats")
def stats():
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS total, ROUND(AVG(predicted_score),1) AS average, "
            "SUM(risk = 'High') AS high_risk FROM predictions").fetchone()
    return jsonify(total=row["total"], average=row["average"] or 0, high_risk=row["high_risk"] or 0)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
