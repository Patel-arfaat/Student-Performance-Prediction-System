"""Creates a synthetic training dataset (data/students.csv).
Replace it with a real dataset that has the same columns to train on real data."""
import numpy as np, pandas as pd, os

rng = np.random.default_rng(42)
N = 1500
df = pd.DataFrame({
    "study_hours": rng.uniform(0, 10, N).round(1),
    "attendance": rng.uniform(40, 100, N).round(1),
    "previous_score": rng.uniform(25, 100, N).round(1),
    "assignment_score": rng.uniform(20, 100, N).round(1),
    "sleep_hours": rng.uniform(4, 10, N).round(1),
    "extracurricular": rng.integers(0, 2, N),
})
final = (0.35 * df.previous_score + 0.20 * df.assignment_score
         + 0.18 * df.attendance + 3.0 * df.study_hours
         - 1.5 * np.abs(df.sleep_hours - 7.5) + 1.0 * df.extracurricular
         + rng.normal(0, 3, N))
df["final_score"] = final.clip(0, 100).round(1)

out = os.path.join(os.path.dirname(__file__), "..", "data", "students.csv")
df.to_csv(out, index=False)
print(f"Saved {len(df)} rows -> {out}")
