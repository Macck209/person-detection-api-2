import importlib


def test_detect_enqueue(monkeypatch):
    captured = {}

    def fake_register(task_id, source):
        captured["registered"] = (task_id, source)

    def fake_publish(message):
        captured["published"] = message

    service_b = importlib.import_module("service_b")
    monkeypatch.setattr(service_b, "_register_task_with_service_a", fake_register)
    monkeypatch.setattr(service_b, "_publish_task", fake_publish)

    app = service_b.app
    client = app.test_client()

    resp = client.post("/detect", json={"url": "http://example.com/test.jpg"})
    assert resp.status_code == 202
    task_id = resp.get_json()["task_id"]
    assert captured["registered"][0] == task_id
    assert captured["published"]["task_id"] == task_id
    assert captured["published"]["source"] == "http://example.com/test.jpg"
