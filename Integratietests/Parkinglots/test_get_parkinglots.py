from dateutil import parser as dateparser
import requests
import pytest
from jsonschema import validate, ValidationError

# Installs: pip install python-dateutil jsonschema


# Schemas

# In these schemas, dates should be iso 8601
# ===================================================================================

# Schema for returning all or more parking lots sessions

parking_lots_session_schema = {
    "type": "object",
    "additionalProperties": {
        "type": "object",
        "properties": {
            # I think we should make at least SID's UUIDv4, hence string
            "id": {"type": "string", "format": "uuid"},
            "parking_lot_id": {"type": "integer"},
            "licenseplate": {"type": "string"},
            "started": {"type": "string",
                        "format": "date"},
            "stopped": {"type": "string",
                        "format": "date"},
            "user": {"type": "string"},
            "duration_minutes": {"type": "integer"},
            "cost": {"type": "number"},
            "currency": {"type": "string"},  # Like "EUR"
            "payment_status": {"type": "string"},

        },
        "required": ["id", "parking_lot_id", "licenseplate", "started", "stopped", "user", "duration_minutes", "cost", "payment_status"]
    }
}

# ===================================================================================

# Schema for returning specific singular parking lot session

parking_lots_specific_session_schema = {
    "type": "object",
    "properties": {
        "id": {"type": "string", "format": "uuid"},
        "parking_lot_id": {"type": "integer"},
        "licenseplate": {"type": "string"},
        "started": {"type": "string",
                    "format": "date"},
        "stopped": {"type": "string",
                    "format": "date"},
        "user": {"type": "string"},
        "duration_minutes": {"type": "integer"},
        "cost": {"type": "number"},
        "currency": {"type": "string"},  # Like "EUR"
        "payment_status": {"type": "string"},

    },
    "required": ["id", "parking_lot_id", "licenseplate", "started", "stopped", "user", "duration_minutes", "cost", "payment_status"]
}

# ===================================================================================

# Schema for returning all parking lots

parking_lots_schema = {

    "type": "object",
    "additionalProperties": {
        "type": "object",
        "properties": {
            "id": {"type": "string"},
            "name": {"type": "string"},
            "location": {"type": "string"},
            "address": {"type": "string"},
            "capacity": {"type": "integer"},
            "reserved": {"type": "integer"},
            "tariff": {"type": "number"},
            "daytariff": {"type": "number"},
            "currency": {"type": "string"},  # Like "EUR"
            "created_at": {
                "type": "string",
                "format": "date"
            },
            "coordinates": {
                "type": "object",
                "properties": {
                    "lat": {"type": "number"},
                    "lng": {"type": "number"}
                },
                "required": ["lat", "lng"]
            }

        },
        "required": ["id", "name", "location", "address", "capacity", "reserved", "tariff", "daytariff", "currency", "created_at", "coordinates"]
    }
}


# ===================================================================================

# Schema for returning a specific parking lot

specific_parking_lot_schema = {

    "type": "object",
    "properties": {
        "id": {"type": "string"},
        "name": {"type": "string"},
        "location": {"type": "string"},
        "address": {"type": "string"},
        "capacity": {"type": "integer"},
        "reserved": {"type": "integer"},
        "tariff": {"type": "number"},
        "daytariff": {"type": "number"},
        "currency": {"type": "string"},  # Like "EUR"
        "created_at": {
            "type": "string",
            "format": "date"
        },
        "coordinates": {
            "type": "object",
            "properties": {
                "lat": {"type": "number"},
                "lng": {"type": "number"}
            },
            "required": ["lat", "lng"]
        }

    },
    "required": ["id", "name", "location", "address", "capacity", "reserved", "tariff", "daytariff", "currency", "created_at", "coordinates"]
}


# ===================================================================================


# Test unauthorized


# Checks if you can't access all parking lots without a token


def test_parking_lots_unauthorized(admin_session):
    url = admin_session['url'] + 'parking-lots/'
    response = requests.get(url, headers={})

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"

# Checks if you can't access a specific parking lot without a token


def test_parking_lots_lid_unauthorized(admin_session):
    url = admin_session['url'] + 'parking-lots/1485'
    response = requests.get(url, headers={})

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"

# Checks if you can't access all sessions as a admin without a token


def test_sessions_unauthorized(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions'

    response = requests.get(url)

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"

# Checks if you can't access all sessions as a user without a token


def test_sessions_unauthorized(user_session):
    url = user_session['url'] + '/parking-lots/1/sessions'

    response = requests.get(url)

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"


# Checks if you can't access a specific session as a admin without a token


def test_sessions_unauthorized_no_admin(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(url)

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"

# Checks if you can't access a specific session as a user without a token


def test_sessions_unauthorized_no_user(user_session):
    url = user_session['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(url)

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 401
    assert response.text == "Unauthorized: Invalid or missing session token"


# ===================================================================================

# Test forbidden


# Checks if you can't access all sessions with a user token (non-admin)


def test_get_sessions_as_unauthorized_user(user_session):
    url = user_session['url'] + '/parking-lots/1/sessions'

    response = requests.get(
        url,
        headers={"Authorization": user_session["session_token"]}
    )

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 403
    assert response.text == "Access denied"

# Checks if a user has access to a session that isn't theirs


def test_sessions_forbidden(user_session):
    url = user_session['url'] + '/parking-lots/1/sessions/1'

    response = requests.get(
        url,
        headers={"Authorization": user_session["session_token"]}
    )

    content_type = response.headers.get("Content-Type")

    assert content_type.startswith("application/json")
    assert content_type is not None
    assert response.status_code == 403
    assert response.text == "Access denied"

# ===================================================================================

# Test not found


# Checks parking lot id 0


def test_parking_lot_not_found(admin_session):
    url = admin_session['url'] + '/parking-lots/0'

    response = requests.get(
        url,
        headers={"Authorization": admin_session['session_token']})

    assert response.status_code == 404
    assert response.text == "Parking lot not found"

# Checks negative parking lot id


def test_parking_lot_not_found_negative(admin_session):
    url = admin_session['url'] + '/parking-lots/-1'

    response = requests.get(
        url,
        headers={"Authorization": admin_session['session_token']})

    assert response.status_code == 404
    assert response.text == "Parking lot not found"

# Checks nonexistent parking lot id


def test_parking_lot_not_found_nonexistent(admin_session):
    url = admin_session['url'] + '/parking-lots/99999999999999'

    response = requests.get(
        url,
        headers={"Authorization": admin_session['session_token']})

    assert response.status_code == 404
    assert response.text == "Parking lot not found"

# Checks negative session id


def test_negative_sid(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/-1'

    response = requests.get(
        url,
        headers={"Authorization": admin_session["session_token"]}
    )

    assert response.status_code == 404

# Checks nonexistent session id


def test_out_of_range_sid(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/9999999999999'

    response = requests.get(
        url,
        headers={"Authorization": admin_session["session_token"]}
    )

    assert response.status_code == 404

# Checks session id 0


def test_zero_sid(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions/0'

    response = requests.get(
        url,
        headers={"Authorization": admin_session["session_token"]}
    )

    assert response.status_code == 404

# ===================================================================================

# Test authorized


# Checks if an admin has access to all parking lots


def test_parking_lots_authorized(admin_session):
    url = admin_session['url'] + 'parking-lots/'

    response = requests.get(
        url, headers={"Authorization": admin_session['session_token']})

    content_type = response.headers.get("Content-Type")

    assert content_type is not None
    assert content_type.startswith("application/json")
    assert response.status_code == 200

    data = response.json()

    try:
        validate(instance=data, schema=parking_lots_schema)
    except ValidationError as err:
        pytest.fail(f"Json response validation failed: {err.message}")

#  Checks if an admin can access a specific parking lot


def test_parking_lot_lid_authorized_admin(admin_session):
    url = admin_session['url'] + '/parking-lots/1'

    response = requests.get(
        url,
        headers={"Authorization": admin_session['session_token']})

    content_type = response.headers.get("Content-Type")

    assert content_type is not None
    assert content_type.startswith("application/json")
    assert response.status_code == 200

    data = response.json()

    try:
        validate(instance=data, schema=specific_parking_lot_schema)
    except ValidationError as err:
        pytest.fail(f"Json response validation failed: {err.message}")


#  Checks if a user can access a specific parking lot


def test_parking_lot_lid_authorized_user(user_session):
    url = user_session['url'] + '/parking-lots/1'

    response = requests.get(
        url,
        headers={"Authorization": user_session['session_token']})

    content_type = response.headers.get("Content-Type")

    assert content_type is not None
    assert content_type.startswith("application/json")
    assert response.status_code == 200

    data = response.json()

    try:
        validate(instance=data, schema=specific_parking_lot_schema)
    except ValidationError as err:
        pytest.fail(f"Json response validation failed: {err.message}")


# Checks if a user can get all of their sessions


def test_get_own_sessions_as_authorized_user(user_session):
    url = user_session['url'] + '/parking-lots/1/sessions'

    response = requests.get(
        url,
        headers={"Authorization": user_session["session_token"]}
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


# Checks if an admin has access to all sessions


def test_get_sessions_as_admin(admin_session):
    url = admin_session['url'] + '/parking-lots/1/sessions'

    response = requests.get(
        url,
        headers={"Authorization": admin_session["session_token"]}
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

# Checks if a user can access a (their) specific session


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

# Checks if an admin can access a specific session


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
