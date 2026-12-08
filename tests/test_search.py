from jobfeed.feed import load, search, fresher_feed

JOBS = load()

def test_default_is_the_fresher_feed_sorted_newest_first():
    out = search(JOBS)
    assert len(out) == len(fresher_feed(JOBS))
    dates = [j["posted_on"] for j in out]
    assert dates == sorted(dates, reverse=True)

def test_city_filter_accepts_any_spelling():
    for spelling in ("Pune", "pune", "PUNE"):
        out = search(JOBS, city=spelling)
        assert out and all(j["city"] == "Pune" for j in out)
    assert search(JOBS, city="bangalore") == search(JOBS, city="Bengaluru")
    assert search(JOBS, city="gurgaon") == search(JOBS, city="Gurugram")

def test_role_contains_ignores_case():
    out = search(JOBS, role_contains="ANALYST")
    assert out and all("analyst" in j["title"].lower() for j in out)

def test_filters_combine():
    out = search(JOBS, city="Pune", role_contains="analyst")
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in out)

def test_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS, fresher_only=True))

def test_no_match_and_bad_input_do_not_crash():
    assert search(JOBS, city="Atlantis") == []
    assert search(None) == []
    assert search([{"title": "Dev"}], fresher_only=False)[0]["title"] == "Dev"  # missing fields
