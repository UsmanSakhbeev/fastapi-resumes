def register(client, email="u1@example.com", password="secret123"):
    return client.post("/auth/register", json={"email": email, "password": password})

def login_get_token(client, email="u1@example.com", password="secret123"):
    r = client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]

def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}

def create_resume(client, token, title="CV", content="Hello"):
    return client.post("/resumes", headers=auth_headers(token), json={"title": title, "content": content})
