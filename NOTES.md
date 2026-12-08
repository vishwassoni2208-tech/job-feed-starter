@'
**What broke:** (1) `min_years` used the last number, so "0-2 yrs" counted as 2 and real fresher posts were dropped. (2) `normalize_city` looked up aliases case-sensitively, so "bangalore" worked but "Bangalore"/"GURGAON" did not. (3) `dedupe` compared raw text, so "Data Analyst" vs "DATA ANALYST" and "Delhi" vs "New Delhi" counted as different posts.
**What I changed:** first number in `min_years`; lower-case alias lookup; `dedupe` key is lower-case + normalized city (url is not in the key). Added `search()` (newest first) and a Flask `GET /jobs?city=&q=&fresher_only=` that returns JSON errors. Original tests untouched, I added tests/test_search.py and tests/test_api.py.
**Result:** fresher feed went from 132 to 164 posts (231 unique posts overall, 325 raw).
**Threw away:** the frontend track (did backend only) and the URL in the dedupe key (company + title + city is enough).
**Not done / limits:** I did not deploy it, so no live URL yet. Titles like "Senior Software Engineer" with "Fresher" experience are kept as the data says; I did not second-guess the data.
'@ | Set-Content -Path NOTES.md -Encoding ascii