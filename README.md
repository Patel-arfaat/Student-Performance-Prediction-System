# Student Performance Prediction System

Frontend (HTML/CSS/JS) + Backend (Flask) + Database (SQLite) + ML model (scikit-learn Random Forest).

## Folder structure
```
backend/    app.py (API), db.py, generate_data.py, train_model.py
database/   schema.sql  (students.db is created automatically on first run)
frontend/   index.html, style.css, script.js
data/       students.csv (training data)
```

## Run it
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt

cd backend
python generate_data.py        # creates data/students.csv (skip if you have your own dataset)
python train_model.py          # trains and saves model.joblib
python app.py                  # starts server
```
Open http://127.0.0.1:5000 in your browser.

## API
| Method | Endpoint | Purpose |
|---|---|---|
| POST | /api/predict | Predict and save a result |
| GET | /api/predictions | Last 100 saved predictions |
| DELETE | /api/predictions/<id> | Delete a prediction |
| GET | /api/stats | Totals and average |

## Using a real dataset
Make a CSV at `data/students.csv` with columns: study_hours, attendance, previous_score, assignment_score, sleep_hours, extracurricular, final_score. Then run `python train_model.py` again.

Note: the included dataset is synthetic (generated for demonstration), so predictions show the working system and are not real-world accurate.
