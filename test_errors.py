import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

SARA = {"name": "Sara", "email": "sara@example.com", "major": "CS", "gpa": 3.8}
ALI = {"name": "Ali", "email": "ali@example.com", "major": "Math", "gpa": 3.0}


@pytest.fixture
def client():
    """Each test gets a fresh in-memory database; students.db is not touched."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


def assert_error(response, status_code, error, message):
    assert response.status_code == status_code
    assert response.json() == {
        "error": error,
        "message": message,
        "status_code": status_code,
    }


def test_normal_flow_still_works(client):
    created = client.post("/students", json=SARA)
    assert created.status_code == 201
    assert created.json() == {"id": 1, **SARA}
    assert client.get("/students/1").json() == {"id": 1, **SARA}
    assert client.patch("/students/1", json={"gpa": 4.0}).json()["gpa"] == 4.0
    assert len(client.get("/students", params={"min_gpa": 3.5}).json()) == 1
    assert client.delete("/students/1").status_code == 200
    assert client.get("/students").json() == []


def test_not_found(client):
    expected = (404, "Not Found", "Student 99 not found")
    assert_error(client.get("/students/99"), *expected)
    assert_error(client.delete("/students/99"), *expected)
    assert_error(client.put("/students/99", json=SARA), *expected)
    assert_error(client.patch("/students/99", json={"gpa": 3.0}), *expected)


def test_duplicate_email(client):
    client.post("/students", json=SARA)
    client.post("/students", json=ALI)
    expected = (409, "Duplicate", "Email sara@example.com is already registered")
    same_email = {"email": SARA["email"]}
    assert_error(client.post("/students", json=SARA), *expected)
    assert_error(client.put("/students/2", json={**ALI, **same_email}), *expected)
    assert_error(client.patch("/students/2", json=same_email), *expected)


def test_blank_name(client):
    client.post("/students", json=ALI)
    expected = (422, "Validation Error", "Name cannot be blank")
    blank = {**SARA, "name": "   "}
    assert_error(client.post("/students", json=blank), *expected)
    assert_error(client.put("/students/1", json=blank), *expected)
    assert_error(client.patch("/students/1", json={"name": "   "}), *expected)
