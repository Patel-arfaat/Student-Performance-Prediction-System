CREATE TABLE IF NOT EXISTS students (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    roll_no    TEXT NOT NULL UNIQUE,
    name       TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS predictions (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id       INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    study_hours      REAL NOT NULL,   -- per day
    attendance       REAL NOT NULL,   -- percent
    previous_score   REAL NOT NULL,   -- percent
    assignment_score REAL NOT NULL,   -- percent
    sleep_hours      REAL NOT NULL,   -- per day
    extracurricular  INTEGER NOT NULL DEFAULT 0,
    predicted_score  REAL NOT NULL,
    grade            TEXT NOT NULL,
    risk             TEXT NOT NULL,
    created_at       TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_predictions_student ON predictions(student_id);
