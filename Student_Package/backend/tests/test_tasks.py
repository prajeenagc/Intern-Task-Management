
import uuid


def test_task_creation(client):
    # Register a test user
    email = f"student_{uuid.uuid4().hex[:8]}@example.com"

    register_response = client.post(
        "/auth/register",
        json={
            "name": "Test Student",
            "email": email,
            "password": "TestPassword123"
        }
    )

    assert register_response.status_code == 201

    user_data = register_response.json()["user"]
    token = register_response.json()["token"]

    headers = {
        "Authorization": f"Bearer {token}"
    }

    # Create a project
    project_response = client.post(
        "/projects",
        json={
            "name": "Test Project",
            "description": "Project for automated testing"
        },
        headers=headers
    )

    assert project_response.status_code == 201

    project_id = project_response.json()["id"]

    # Create a task
    task_response = client.post(
        "/tasks",
        json={
            "title": "Test Task",
            "description": "Testing task creation",
            "status": "PENDING",
            "priority": "HIGH",
            "dueDate": None,
            "projectId": project_id
        },
        headers=headers
    )

    assert task_response.status_code == 201

    task = task_response.json()

    assert task["title"] == "Test Task"
    assert task["status"] == "PENDING"
    assert task["priority"] == "HIGH"
    assert task["projectId"] == project_id
    assert task["ownerId"] == user_data["id"]


def test_user_cannot_access_another_users_task(client):
    # Register Student One
    user1_response = client.post(
        "/auth/register",
        json={
            "name": "Student One",
            "email": f"student1_{uuid.uuid4().hex[:8]}@example.com",
            "password": "TestPassword123"
        }
    )

    assert user1_response.status_code == 201

    token1 = user1_response.json()["token"]
    headers1 = {"Authorization": f"Bearer {token1}"}

    # Register Student Two
    user2_response = client.post(
        "/auth/register",
        json={
            "name": "Student Two",
            "email": f"student2_{uuid.uuid4().hex[:8]}@example.com",
            "password": "TestPassword123"
        }
    )

    assert user2_response.status_code == 201

    token2 = user2_response.json()["token"]
    headers2 = {"Authorization": f"Bearer {token2}"}

    # Student One creates a project
    project_response = client.post(
        "/projects",
        json={
            "name": "Ownership Test Project",
            "description": "Testing task ownership"
        },
        headers=headers1
    )

    assert project_response.status_code == 201

    project_id = project_response.json()["id"]

    # Student One creates a task
    task_response = client.post(
        "/tasks",
        json={
            "title": "Student One Task",
            "description": "Private task",
            "status": "PENDING",
            "priority": "HIGH",
            "dueDate": None,
            "projectId": project_id
        },
        headers=headers1
    )

    assert task_response.status_code == 201

    task_id = task_response.json()["id"]

    # Student Two tries to access Student One's task
    response = client.get(
        f"/tasks/{task_id}",
        headers=headers2
    )

    assert response.status_code == 403
