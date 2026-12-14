"""Trains the model and saves it to backend/model.joblib"""
import os, joblib, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

HERE = os.path.dirname(__file__)
FEATURES = ["study_hours", "attendance", "previous_score",
            "assignment_score", "sleep_hours", "extracurricular"]

def main():
    df = pd.read_csv(os.path.join(HERE, "..", "data", "students.csv"))
    X, y = df[FEATURES], df["final_score"]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=1)
    model = RandomForestRegressor(n_estimators=250, random_state=1, n_jobs=-1)
    model.fit(X_tr, y_tr)
    pred = model.predict(X_te)
    print(f"MAE: {mean_absolute_error(y_te, pred):.2f}   R2: {r2_score(y_te, pred):.3f}")
    joblib.dump(model, os.path.join(HERE, "model.joblib"))
    print("Model saved.")

if __name__ == "__main__":
    main()
