from dateutil import parser as dateparser
import requests
import pytest
from jsonschema import validate, ValidationError

# Installs: pip install python-dateutil jsonschema

# Schemas

parking_lots_specific_session_schema = {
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

# Checks if you can access a session as a admin without a token


def test_sessions_unauthorized_no_admin(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(url)

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: No user found"

# Checks if you can access a session as a user without a token


def test_sessions_unauthorized_no_user(user_session):
    url = user_session['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(url)

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: No user found"

# Checks if a user has access to a session that isn't theirs


def test_sessions_forbidden(user_session):
    url = user_session['url'] + '/parking-lots/1/sessions/9999'

    response = requests.get(
        url,
        headers={"Authorization": user_session["session_token"]}
    )

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 403
    assert response.text == "Access denied"

# Checks if a user can access a specific session


def test_get_specific_session_as_user(user_session):
    url = user_session['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(
        url,
        headers={"Authorization": user_session["session_token"]}
    )

    data = response.json()

    started = dateparser.isoparse(data["started"])
    stopped = dateparser.isoparse(data["stopped"])

    content_type = response.headers.get("Content-Type")

    assert response.status_code == 200
    assert content_type is not None
    assert content_type.startswith("application/json")
    assert data["cost"] >= 0
    assert stopped >= started
    try:
        validate(instance=data, schema=parking_lots_specific_session_schema)
    except ValidationError as err:
        pytest.fail(f"Json response validation failed: {err.message}")

# Checks if a admin can access a specific session


def test_get_specific_session_as_admin(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(
        url,
        headers={"Authorization": admin_session["session_token"]}
    )

    data = response.json()

    started = dateparser.isoparse(data["started"])
    stopped = dateparser.isoparse(data["stopped"])

    content_type = response.headers.get("Content-Type")

    assert response.status_code == 200
    assert content_type is not None
    assert content_type.startswith("application/json")
    assert data["cost"] >= 0
    assert stopped >= started
    try:
        validate(instance=data, schema=parking_lots_specific_session_schema)
    except ValidationError as err:
        pytest.fail(f"Json response validation failed: {err.message}")

# Check out of range values


def test_negative_sid(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/-1'

    response = requests.get(
        url,
        headers={"Authorization": admin_session["session_token"]}
    )

    assert response.status_code == 404


def test_out_of_range_sid(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/9999999999999'

    response = requests.get(
        url,
        headers={"Authorization": admin_session["session_token"]}
    )

    assert response.status_code == 404


def test_zero_sid(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/0'

    response = requests.get(
        url,
        headers={"Authorization": admin_session["session_token"]}
    )

    assert response.status_code == 404
