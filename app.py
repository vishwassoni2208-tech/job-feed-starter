"""Small HTTP layer on top of jobfeed.

Run locally:   python app.py          (then open http://127.0.0.1:5000/jobs?city=Pune&q=analyst)
Production:    gunicorn app:app
"""
import os

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from jobfeed.feed import load, search

app = Flask(__name__)
app.json.sort_keys = False  # keep the job fields in file order

_JOBS = None  # the file is read once, then reused for every request

TRUE_WORDS = {"1", "true", "yes", "y"}
FALSE_WORDS = {"0", "false", "no", "n"}

def get_jobs():
    global _JOBS
    if _JOBS is None:  # only cache on success, so a fixed file works without a restart
        _JOBS = load()
    return _JOBS

@app.get("/")
def index():
    return jsonify(
        message="Job feed API",
        try_this="/jobs?city=Pune&q=analyst",
        params={"city": "optional", "q": "optional, matches the job title", "fresher_only": "true (default) or false"},
    )

@app.get("/jobs")
def jobs():
    # ?fresher_only=false turns the fresher filter off; anything unclear is a 400, not a guess
    raw = request.args.get("fresher_only", "true").strip().lower()
    if raw in TRUE_WORDS:
        fresher_only = True
    elif raw in FALSE_WORDS:
        fresher_only = False
    else:
        return jsonify(error="fresher_only must be true or false"), 400

    try:
        data = get_jobs()
    except (OSError, ValueError) as e:
        app.logger.error("could not load jobs: %s", e)
        return jsonify(error="job data is not available right now"), 500

    results = search(
        data,
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
        fresher_only=fresher_only,
    )
    return jsonify(results)

# every error comes back as JSON, never an HTML page
@app.errorhandler(HTTPException)
def http_error(e):
    return jsonify(error=e.description), e.code

@app.errorhandler(Exception)
def unexpected_error(e):
    app.logger.exception("unexpected error")
    return jsonify(error="something went wrong"), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
