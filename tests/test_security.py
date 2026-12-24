
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app import main as api


# Test-only secret. Never use production credentials.
TEST_SECRET = "test-only-" + "A" * 48

CUSTOMERS = [
    {
        "id": 1,
        "name": "Test Customer One",
        "email": "customer1@example.com",
        "owner_subject": "lab-user-1"
    },
    {
        "id": 2,
        "name": "Test Customer Two",
        "email": "customer2@example.com",
        "owner_subject": "lab-user-2"
    }
]


# Simulated database for isolated unit tests.
class FakeCursor:
    def __init__(self):
        self.rows = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def execute(self, sql, params):
        query = " ".join(sql.lower().split())

        assert "from public.customers" in query

        # Individual customer lookup must enforce ownership.
        if "where id = %s and owner_subject = %s" in query:
            customer_id, owner = params

            self.rows = [
                c for c in CUSTOMERS
                if c["id"] == customer_id
                and c["owner_subject"] == owner
            ]

        # Customer listings must also enforce ownership.
        elif "where owner_subject = %s" in query:
            (owner,) = params

            self.rows = [
                c for c in CUSTOMERS
                if c["owner_subject"] == owner
            ]

        else:
            raise AssertionError(
                "SECURITY FAILURE: Missing ownership filter"
            )

    def fetchone(self):
        if not self.rows:
            return None
        return self._public_record(self.rows[0])

    def fetchall(self):
        return [self._public_record(c) for c in self.rows]

    @staticmethod
    def _public_record(customer):
        return {
            "id": customer["id"],
            "name": customer["name"],
            "email": customer["email"]
        }


class FakeConnection:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def cursor(self):
        return FakeCursor()


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", TEST_SECRET)

    # Never connect to the real PostgreSQL database.
    monkeypatch.setattr(
        api,
        "get_db_connection",
        lambda: FakeConnection()
    )

    api.app.config.update(TESTING=True)

    return api.app.test_client()


def make_token(
    subject="lab-user-1",
    expires_in=600,
    secret=TEST_SECRET,
    audience="customer-api"
):
    now = datetime.now(timezone.utc)

    return jwt.encode(
        {
            "sub": subject,
            "iss": "pi-devsecops-lab",
            "aud": audience,
            "iat": now,
            "exp": now + timedelta(seconds=expires_in)
        },
        secret,
        algorithm="HS256"
    )


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


# -------- Authentication tests --------

def test_health_endpoint_is_public(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_missing_token_rejected(client):
    response = client.get("/customers")

    assert response.status_code == 401


def test_invalid_token_rejected(client):
    response = client.get(
        "/customers",
        headers=auth_headers("invalid-token")
    )

    assert response.status_code == 401


def test_expired_token_rejected(client):
    token = make_token(expires_in=-60)

    response = client.get(
        "/customers",
        headers=auth_headers(token)
    )

    assert response.status_code == 401


def test_wrong_signature_rejected(client):
    token = make_token(secret="B" * 64)

    response = client.get(
        "/customers",
        headers=auth_headers(token)
    )

    assert response.status_code == 401


def test_wrong_audience_rejected(client):
    token = make_token(audience="another-api")

    response = client.get(
        "/customers",
        headers=auth_headers(token)
    )

    assert response.status_code == 401


def test_customer_detail_requires_authentication(client):
    response = client.get("/customers/1")

    assert response.status_code == 401


# -------- BOLA authorisation tests --------

@pytest.mark.parametrize(
    "subject,customer_id,expected_status",
    [
        ("lab-user-1", 1, 200),
        ("lab-user-1", 2, 404),
        ("lab-user-2", 2, 200),
        ("lab-user-2", 1, 404)
    ]
)
def test_customer_ownership(
    client, subject, customer_id, expected_status
):
    token = make_token(subject=subject)

    response = client.get(
        f"/customers/{customer_id}",
        headers=auth_headers(token)
    )

    assert response.status_code == expected_status

    if expected_status == 200:
        assert response.json["id"] == customer_id


@pytest.mark.parametrize(
    "subject,expected_id",
    [
        ("lab-user-1", 1),
        ("lab-user-2", 2)
    ]
)
def test_customer_list_is_owner_filtered(
    client, subject, expected_id
):
    token = make_token(subject=subject)

    response = client.get(
        "/customers",
        headers=auth_headers(token)
    )

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["id"] == expected_id
