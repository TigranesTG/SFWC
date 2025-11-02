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


def test_sessions_unauthorized(login_as_admin):
    url = login_as_admin['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(url)

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"

# Checks if you can access a session as a user without a token


def test_sessions_unauthorized(login_as_user):
    url = login_as_user['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(url)

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"

# Checks if a user has access to a session that isn't theirs


def test_sessions_forbidden(login_as_user):
    url = login_as_user['url'] + '/parking-lots/1/sessions/9999'

    response = requests.get(
        url,
        headers={"Authorization": login_as_user}
    )

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 403
    assert response.text == "Access denied"

# Checks if a user can access a specific session


def test_get_specific_session_as_user(login_as_user):
    url = login_as_user['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(
        url,
        headers={"Authorization": login_as_user}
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


def test_get_specific_session_as_admin(login_as_admin):
    url = login_as_admin['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(
        url,
        headers={"Authorization": login_as_admin}
    )

    data = response.json()

    started = dateparser.isoparse(["started"])
    stopped = dateparser.isoparse(["stopped"])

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


def test_negative_sid(login_as_admin):
    url = login_as_admin['url'] + '/parking-lots/1/sessions/-1'

    response = requests.get(
        url,
        headers={"Authorization": login_as_admin}
    )

    assert response.status_code == 404


def test_out_of_range_sid(login_as_admin):
    url = login_as_admin['url'] + '/parking-lots/1/sessions/9999999999999'

    response = requests.get(
        url,
        headers={"Authorization": login_as_admin}
    )

    assert response.status_code == 404


def test_zero_sid(login_as_admin):
    url = login_as_admin['url'] + '/parking-lots/1/sessions/0'

    response = requests.get(
        url,
        headers={"Authorization": login_as_admin}
    )

    assert response.status_code == 404
