import importlib


def test_create_and_get_task(tmp_path, monkeypatch):
    db_path = tmp_path / "results.db" # temp db file
    monkeypatch.setenv("RESULTS_DB_PATH", str(db_path)) # settest db path

    # reload module to pick up test db path
    service_a = importlib.import_module("service_a")
    importlib.reload(service_a)

    app = service_a.app
    client = app.test_client()

    # post
    task_payload = {"task_id": "test-task", "source": "http://example.com/img.jpg"}
    create_resp = client.post("/tasks", json=task_payload)
    assert create_resp.status_code == 201

    # get
    status_resp = client.get("/tasks/test-task")
    assert status_resp.status_code == 200
    data = status_resp.get_json()
    assert data["id"] == "test-task"
    assert data["status"] == "pending"
