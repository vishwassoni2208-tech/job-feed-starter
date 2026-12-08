import app as api

client = api.app.test_client()

def test_jobs_filters_and_order():
    r = client.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    data = r.get_json()
    assert data and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)

def test_no_params_returns_the_fresher_feed():
    assert len(client.get("/jobs").get_json()) > 0

def test_bad_flag_is_a_400_json():
    r = client.get("/jobs?fresher_only=maybe")
    assert r.status_code == 400 and "error" in r.get_json()

def test_unknown_route_is_json_404():
    r = client.get("/nope")
    assert r.status_code == 404 and "error" in r.get_json()

def test_missing_data_file_is_a_clean_500(monkeypatch):
    def boom():
        raise FileNotFoundError("gone")
    monkeypatch.setattr(api, "_JOBS", None)
    monkeypatch.setattr(api, "load", boom)
    r = client.get("/jobs")
    assert r.status_code == 500 and "error" in r.get_json()
