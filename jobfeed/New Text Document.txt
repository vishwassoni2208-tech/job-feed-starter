"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from datetime import date
from pathlib import Path

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# repo root = the folder above jobfeed/, so load() works no matter where we run from
_ROOT = Path(__file__).resolve().parent.parent

def load(path="data/jobs.json"):
    p = Path(path)
    # a relative path is tried from the current folder first, then from the repo root
    if not p.is_absolute() and not p.exists():
        p = _ROOT / p
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"{p} is not valid JSON: {e}") from e
    if not isinstance(data, list):
        raise ValueError(f"{p} should hold a list of jobs")
    return data

def normalize_city(city):
    # collapse stray spaces, then look the alias up in lower case ("Bangalore" == "bangalore")
    c = " ".join(str(city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    # "0-2 yrs" accepts 0 years, so the FIRST number is the minimum (was nums[-1])
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        # case/space-insensitive key; city goes through normalize_city so
        # "Delhi" and "New Delhi" count as one place. The url is NOT in the key,
        # which is why tracking params like ?utm_source never matter.
        k = (
            " ".join(str(j.get("company") or "").lower().split()),
            " ".join(str(j.get("title") or "").lower().split()),
            normalize_city(j.get("city")),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]

def _posted(job):
    # a missing or broken date should not crash the sort, it just goes to the bottom
    try:
        return date.fromisoformat(job.get("posted_on") or "")
    except (TypeError, ValueError):
        return date.min

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean the jobs, filter by city / role text, return newest first.

    city           -- any spelling works ("pune", "Bangalore", "gurgaon")
    role_contains  -- case-insensitive text to look for in the job title
    fresher_only   -- True keeps only 0-1 year posts, False keeps everything
    """
    jobs = jobs or []
    if fresher_only:
        pool = fresher_feed(jobs)
    else:
        pool = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]

    if city and str(city).strip():
        want = normalize_city(city)  # same cleaning as the data, so both sides match
        pool = [j for j in pool if j["city"] == want]

    if role_contains and str(role_contains).strip():
        needle = str(role_contains).strip().lower()
        pool = [j for j in pool if needle in str(j.get("title") or "").lower()]

    # sorted() is stable, so jobs posted on the same day keep their file order
    return sorted(pool, key=_posted, reverse=True)
