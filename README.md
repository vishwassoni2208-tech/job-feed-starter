# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install -r requirements.txt pytest && pytest -q`. All tests pass. See `ISSUE.md` and `NOTES.md`.

## API (backend track)
    python app.py                      # http://127.0.0.1:5000
    GET /jobs?city=Pune&q=analyst      # JSON list, newest first
    GET /jobs?fresher_only=false       # include non-fresher posts too

`city` accepts any spelling (pune, Bangalore, gurgaon). `q` matches the job title, ignoring case.
Production: `gunicorn app:app`. Errors come back as JSON (400 for a bad flag, 404, 500).
