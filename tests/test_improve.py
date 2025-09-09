from tests.utils import register, login_get_token, auth_headers, create_resume

def test_improve_uses_db_content_and_writes_history(client):
    register(client, "i1@example.com", "secret123")
    tok = login_get_token(client, "i1@example.com", "secret123")
    r = create_resume(client, tok, "T", "Base text")
    rid = r.json()["id"]

    r = client.post(f"/resumes/{rid}/improve", headers=auth_headers(tok), json={})
    assert r.status_code == 200
    data = r.json()
    assert data["improved_text"].endswith(" [Improved]")
    assert data["history_id"] is not None

    r = client.get(f"/resumes/{rid}/improvements", headers=auth_headers(tok))
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1
    assert items[0]["improved_text"].endswith(" [Improved]")

def test_improve_with_custom_text(client):
    register(client, "i2@example.com", "secret123")
    tok = login_get_token(client, "i2@example.com", "secret123")
    r = create_resume(client, tok, "T", "Base text")
    rid = r.json()["id"]

    r = client.post(f"/resumes/{rid}/improve", headers=auth_headers(tok), json={"text": "Hello"})
    assert r.status_code == 200
    assert r.json()["improved_text"] == "Hello [Improved]"

def test_improve_forbidden_for_non_owner(client):
    register(client, "o1@example.com", "secret123")
    t_owner = login_get_token(client, "o1@example.com", "secret123")
    r = create_resume(client, t_owner, "T", "C")
    rid = r.json()["id"]

    register(client, "o2@example.com", "secret123")
    t_other = login_get_token(client, "o2@example.com", "secret123")

    assert client.post(f"/resumes/{rid}/improve", headers=auth_headers(t_other), json={}).status_code == 403
    assert client.get(f"/resumes/{rid}/improvements", headers=auth_headers(t_other)).status_code == 403
