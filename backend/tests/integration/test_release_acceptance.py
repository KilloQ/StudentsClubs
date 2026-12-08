"""Release acceptance checks mapped to the mandatory FR in docs/04-testing.md."""
import pytest
from app.api.auth import get_current_user
from app.db.models import User, ClubCategory
from app.main import app

pytestmark = [pytest.mark.integration, pytest.mark.asyncio]

async def test_release_club_lifecycle(api_client, db_session):
    teacher = User(username="release_teacher", full_name="Teacher", password_hash="x", role="teacher", is_teacher=True)
    other = User(username="release_other", full_name="Other", password_hash="x", role="teacher", is_teacher=True)
    student = User(username="release_student", full_name="Student", password_hash="x", role="student", is_teacher=False)
    db_session.add_all([teacher, other, student, ClubCategory(name="Science", sort_order=1)])
    await db_session.commit()
    current = teacher
    async def user():
        return current
    app.dependency_overrides[get_current_user] = user
    created = await api_client.post("/clubs/", json={"title": "Release Robotics", "description": "Demo", "category": "Science", "max_students": 2})
    assert created.status_code == 200
    cid = created.json()["id"]
    schedule = await api_client.post(f"/management/{cid}/schedule", json={"day_of_week": "Monday", "start_time": "15:00", "location": "101"})
    assert schedule.status_code == 200
    sid = schedule.json()["id"]
    updated = await api_client.put(f"/clubs/{cid}", json={"description": "Updated"})
    assert updated.status_code == 200
    found = await api_client.get("/clubs/", params={"search": "Robotics", "category": "Science", "recruitment_open": True})
    assert found.json()["total"] == 1
    absent = await api_client.get("/clubs/", params={"search": "Missing"})
    assert absent.json()["total"] == 0
    detail = await api_client.get(f"/clubs/{cid}")
    assert detail.json()["description"] == "Updated"
    assert detail.json()["schedules"][0]["location"] == "101"
    current = other
    assert (await api_client.put(f"/clubs/{cid}", json={"title": "Forbidden"})).status_code == 403
    assert (await api_client.post(f"/management/{cid}/attendance", json={"student_id": student.id, "date": "2026-12-08"})).status_code == 403
    current = student
    assert (await api_client.post(f"/clubs/{cid}/join")).status_code == 200
    assert (await api_client.post(f"/clubs/{cid}/join")).status_code == 400
    profile = await api_client.get("/profile/student")
    assert profile.status_code == 200
    assert "Release Robotics" in profile.text
    current = teacher
    members = await api_client.get(f"/management/{cid}/students")
    assert members.json()[0]["student_id"] == student.id
    marked = await api_client.post(f"/management/{cid}/attendance", json={"student_id": student.id, "date": "2026-12-08", "schedule_id": sid})
    assert marked.status_code == 200
    saved = await api_client.get(f"/management/{cid}/attendance", params={"date": "2026-12-08", "schedule_id": sid})
    assert saved.json()["student_ids"] == [student.id]
    current = student
    assert (await api_client.delete(f"/clubs/{cid}/leave")).status_code == 200
    assert "Release Robotics" not in (await api_client.get("/profile/student")).text
    current = teacher
    assert (await api_client.delete(f"/management/{cid}/schedule/{sid}")).status_code == 200
    assert (await api_client.put(f"/clubs/{cid}", json={"recruitment_open": False})).status_code == 200
    current = student
    assert (await api_client.post(f"/clubs/{cid}/join")).status_code == 400
    assert (await api_client.get(f"/clubs/{cid}")).json()["current_students"] == 0

async def test_release_admin_roles_and_category_validation(api_client, db_session):
    admin = User(username="release_admin", full_name="Admin", password_hash="x", role="admin", is_teacher=True)
    student = User(username="release_target", full_name="Target", password_hash="x", role="student", is_teacher=False)
    db_session.add_all([admin, student])
    await db_session.commit()
    current = admin
    async def user():
        return current
    app.dependency_overrides[get_current_user] = user
    assert (await api_client.post("/admin/categories", json={"name": "Robotics"})).status_code == 201
    assert (await api_client.post("/admin/categories", json={"name": "Robotics"})).status_code == 409
    assert (await api_client.post("/admin/categories", json={"name": "Все"})).status_code == 400
    changed = await api_client.put(f"/admin/users/{student.id}/role", json={"role": "teacher"})
    assert changed.status_code == 200
    assert changed.json()["role"] == "teacher"
    current = student
    assert (await api_client.get("/profile/teacher")).status_code == 200
    assert (await api_client.get("/admin/users")).status_code == 403

async def test_release_logout_revokes_refresh(api_client):
    data = {"username": "release_login", "full_name": "Student", "password": "ClubPass123", "password_confirm": "ClubPass123"}
    assert (await api_client.post("/auth/register", json=data)).status_code == 200
    tokens = (await api_client.post("/auth/login", json={"username": data["username"], "password": data["password"]})).json()
    payload = {"refresh_token": tokens["refresh_token"]}
    assert (await api_client.post("/auth/logout", json=payload)).status_code == 200
    assert (await api_client.post("/auth/refresh", json=payload)).status_code == 401
