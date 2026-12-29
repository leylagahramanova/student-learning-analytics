CREATE TABLE IF NOT EXISTS student_details (
    id TEXT PRIMARY KEY, name TEXT, contact_number TEXT, email_id TEXT,
    school_id TEXT, grade TEXT
);
CREATE TABLE IF NOT EXISTS performance_input (
    attempt_id TEXT PRIMARY KEY, child_id TEXT, school_id TEXT,
    submitted_at TIMESTAMP, status TEXT
);
CREATE TABLE IF NOT EXISTS performance_metrics (
    metric_id TEXT PRIMARY KEY, input_id TEXT, processed_date DATE,
    wpm FLOAT, wepm FLOAT, pronunciation FLOAT, fluency FLOAT, noise FLOAT
);
CREATE TABLE IF NOT EXISTS form_responses (
    form_submission_date TIMESTAMP, school_id TEXT PRIMARY KEY, school_name TEXT,
    city TEXT, state TEXT, contact_number TEXT, email_id TEXT, no_of_students INT
);
