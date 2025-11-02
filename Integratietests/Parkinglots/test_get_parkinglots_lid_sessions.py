from dateutil import parser as dateparser
import requests
import pytest
from jsonschema import validate, ValidationError


parking_lots_session_schema = {
    "type": "object",
    "additionalProperties": {
        "type": "object",
        "properties": {
            # I think we should make at least SID's UUIDv4, hence string
            "id": {"type": "string"},

            "parking_lot_id": {"type": "integer"},
            "licenseplate": {"type": "string"},
            "started": {"type": "string"},
            "stopped": {"type": "string"},
            "user": {"type": "string"},
            "duration_minutes": {"type": "integer"},

            # Save money as amount of cents (€19.99 equals 1999 cents)
            "cost": {"type": "integer"},

            "payment_status": {"type": "string"},

        },
        "required": ["id", "parking_lot_id", "licenseplate", "started", "stopped", "user", "duration_minutes", "cost", "payment_status"]
    }
}

# Checks if you can access a session as a admin without a token


def test_sessions_unauthorized(login_as_admin):
    url = login_as_admin['url'] + '/parking-lots/1/sessions'

    response = requests.get(url)
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"

# Checks if you can access a session as a user without a token


def test_sessions_unauthorized(login_as_user):
    url = login_as_user['url'] + '/parking-lots/1/sessions'

    response = requests.get(url)
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"

# Checks if a admin has access to all sessions


def test_get_sessions_as_admin(login_as_admin):
    url = login_as_admin['url'] + '/parking-lots/1/sessions'

    response = requests.get(
        url,
        headers={"Authorization": login_as_admin}
    )

    content_type = response.headers.get("Content-Type")

    assert response.status_code == 200
    assert content_type is not None
    assert content_type.startswith("application/json")

    data = response.json()

    for session in data.values():
        started = dateparser.isoparse(session["started"])
        stopped = dateparser.isoparse(session["stopped"])
        assert stopped >= started
        assert session["cost"] >= 0

    try:
        validate(instance=data, schema=parking_lots_session_schema)
    except ValidationError as err:
        pytest.fail(f"Json response validation failed: {err.message}")

# Checks if a user can get all of their sessions


def test_get_own_sessions_as_user(login_as_user):
    url = login_as_user['url'] + '/parking-lots/1/sessions'

    response = requests.get(
        url,
        headers={"Authorization": login_as_user}
    )

    content_type = response.headers.get("Content-Type")

    assert response.status_code == 200
    assert content_type is not None
    assert content_type.startswith("application/json")

    data = response.json()

    for session in data.values():
        started = dateparser.isoparse(session["started"])
        stopped = dateparser.isoparse(session["stopped"])
        assert stopped >= started
        assert session["cost"] >= 0
        assert session['user'] == "User"

    try:
        validate(instance=data, schema=parking_lots_session_schema)
    except ValidationError as err:
        pytest.fail(f"Json response validation failed: {err.message}")
