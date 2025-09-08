import time
from .utils import register, login_get_token, auth_headers, create_resume

def test_crud_happy_path(client):
    assert register(client).status_code in (201, 409)
    tok = login_get_token(client)

    r = create_resume(client, tok, "My CV", "text")
    assert r.status_code == 201
    resume = r.json()
    rid = resume["id"]

    r = client.get("/resumes", headers=auth_headers(tok))
    assert r.status_code == 200
    items = r.json()
    assert any(it["id"] == rid for it in items)

    r = client.get(f"/resumes/{rid}", headers=auth_headers(tok))
    assert r.status_code == 200
    got = r.json()
    assert got["title"] == "My CV"

    r = client.patch(f"/resumes/{rid}", headers=auth_headers(tok), json={"title": "New"})
    assert r.status_code == 200
    updated = r.json()
    assert updated["title"] == "New"
    assert updated["content"] == "text"

    r = client.delete(f"/resumes/{rid}", headers=auth_headers(tok))
    assert r.status_code == 204

    r = client.get(f"/resumes/{rid}", headers=auth_headers(tok))
    assert r.status_code == 404

def test_validation_and_auth(client):
    r = client.get("/resumes")
    assert r.status_code == 401

    register(client, "u1@example.com", "secret123")
    tok = login_get_token(client, "u1@example.com", "secret123")

    r = client.post("/resumes", headers=auth_headers(tok), json={"title": "", "content": ""})
    assert r.status_code == 422

    r = create_resume(client, tok, "A", "B")
    assert r.status_code == 201
    rid = r.json()["id"]

    r = client.get("/resumes/not_int", headers=auth_headers(tok))
    assert r.status_code == 422

    r = client.patch(f"/resumes/{rid}", headers=auth_headers(tok), json={})
    assert r.status_code == 200

def test_owner_isolation(client):
    register(client, "u1@example.com", "secret123")
    t1 = login_get_token(client, "u1@example.com", "secret123")
    r = create_resume(client, t1, "U1 CV", "text")
    rid = r.json()["id"]

    register(client, "u2@example.com", "secret123")
    t2 = login_get_token(client, "u2@example.com", "secret123")

    r = client.get("/resumes", headers=auth_headers(t2))
    assert r.status_code == 200
    assert all(it["id"] != rid for it in r.json())

    assert client.get(f"/resumes/{rid}", headers=auth_headers(t2)).status_code == 403
    assert client.patch(f"/resumes/{rid}", headers=auth_headers(t2), json={"title": "X"}).status_code == 403
    assert client.delete(f"/resumes/{rid}", headers=auth_headers(t2)).status_code == 403

def test_pagination_basic(client):
    register(client, "u3@example.com", "secret123")
    tok = login_get_token(client, "u3@example.com", "secret123")

    for i in range(3):
        assert create_resume(client, tok, f"T{i}", "C").status_code == 201

    r = client.get("/resumes?limit=2", headers=auth_headers(tok))
    assert r.status_code == 200
    assert len(r.json()) == 2

    r = client.get("/resumes?limit=10&offset=2", headers=auth_headers(tok))
    assert r.status_code == 200
    assert len(r.json()) >= 1
