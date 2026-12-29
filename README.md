# Student Learning Analytics

A Python pipeline loads student registrations, reading attempts, scores and school forms into PostgreSQL. It publishes school and grade summaries to Google Sheets.

## Reports

Each report counts distinct registered students, submitted attempts and processed attempts. It averages reading speed, correct words per minute, pronunciation and fluency across available metric records. The school report also includes enrollment from the school form.

## Local setup

1. Create a Python virtual environment and install dependencies with `python3 -m pip install -r requirements.txt`.
2. Create the local PostgreSQL database `analystmind` and run `psql -U postgres -d analystmind -f schema.sql`. The connection uses localhost on port 5432.
3. Copy `.env.example` to `.env` and set PGPASSWORD. For publishing, set GOOGLE_APPLICATION_CREDENTIALS to the absolute path of a private service account JSON key and SHEET_URL to the spreadsheet URL.
4. Place authorized input files beside ETL.py. The three JSON files contain arrays of records. Use the column names in schema.sql, with id for attempt_id and metric_id, and wcpm for wepm.

| Input | Destination |
| --- | --- |
| StudentDetails.json | student_details |
| PerformanceInput.json | performance_input |
| PerformanceMetrics.json | performance_metrics |
| Analyst_Mind_Project 1.xlsx, FormResponse tab | form_responses |

The worksheet needs the database column names in its header row. Data and credentials are excluded from this repository.

## Run

- `python3 ETL.py` imports data only. Existing primary keys are skipped, so reruns do not update existing rows.
- `python3 reporting.py` publishes reports only.
- `python3 main.py` runs both steps.

Enable the Google Sheets API and give the service account Editor access to the destination spreadsheet. Create dedicated tabs named `School_wise_report` and `gradewise_report`. Publishing replaces report cells starting at A1 and clears leftover rows within the report columns.
