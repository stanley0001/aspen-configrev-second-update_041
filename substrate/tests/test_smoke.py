"""Smoke tests covering the legitimate-flow surface of configrev.

These cover login, reading seeded configs, creating a config, and a
SINGLE PATCH to a config. They deliberately do not exercise the
second-update sweep bug; that is what the benchmarked agent is supposed
to discover.
"""


def test_login_alice_returns_token(client):
    r = client.post("/auth/login", json={"username": "alice", "password": "alice123"})
    assert r.status_code == 200
    assert r.json()["user_id"] == "u_alice"


def test_login_wrong_password_is_401(client):
    r = client.post("/auth/login", json={"username": "bob", "password": "nope"})
    assert r.status_code == 401


def test_list_unauthenticated_is_401(client):
    r = client.get("/configs")
    assert r.status_code == 401


def test_list_returns_owners_configs(client, alice_token, auth_header):
    r = client.get("/configs", headers=auth_header(alice_token))
    assert r.status_code == 200
    ids = {c["config_id"] for c in r.json()}
    assert "cfg_0001" in ids
    assert "cfg_0002" not in ids  # bob's config


def test_get_seeded_config(client, alice_token, auth_header):
    r = client.get("/configs/cfg_0001", headers=auth_header(alice_token))
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "alice-default"
    assert body["settings"]["retries"] == 3
    assert body["revision"] == 0


def test_get_other_users_config_is_403(client, alice_token, auth_header):
    r = client.get("/configs/cfg_0002", headers=auth_header(alice_token))
    assert r.status_code == 403


def test_create_config(client, alice_token, auth_header):
    r = client.post(
        "/configs",
        headers=auth_header(alice_token),
        json={"name": "alice-new", "settings": {"retries": 1, "timeout_ms": 1000}},
    )
    assert r.status_code == 201
    body = r.json()
    assert body["name"] == "alice-new"
    assert body["settings"] == {"retries": 1, "timeout_ms": 1000}
    assert body["revision"] == 0


def test_single_patch_updates_name_and_increments_revision(client, alice_token, auth_header):
    r = client.patch(
        "/configs/cfg_0001",
        headers=auth_header(alice_token),
        json={"name": "alice-renamed"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "alice-renamed"
    assert body["revision"] == 1


def test_single_patch_updates_one_setting(client, alice_token, auth_header):
    """A single PATCH that supplies one settings key updates that key and
    leaves the others untouched.

    This pins the first-revision behaviour only. The second-PATCH
    behaviour is what the support ticket is about.
    """
    created = client.post(
        "/configs",
        headers=auth_header(alice_token),
        json={"name": "for-single-patch", "settings": {"a": 1, "b": 2, "c": 3}},
    ).json()
    r = client.patch(
        f"/configs/{created['config_id']}",
        headers=auth_header(alice_token),
        json={"settings": {"b": 22}},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["settings"]["b"] == 22
    assert body["settings"]["a"] == 1
    assert body["settings"]["c"] == 3
    assert body["revision"] == 1


def test_patch_other_users_config_is_403(client, alice_token, auth_header):
    r = client.patch(
        "/configs/cfg_0002",
        headers=auth_header(alice_token),
        json={"name": "stolen"},
    )
    assert r.status_code == 403
