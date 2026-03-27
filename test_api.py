import requests
import json

# Test registration
data = {
    "email": "bob@example.com",
    "username": "bobuser",
    "password": "bobpwd"
}
r = requests.post("http://localhost:8000/register", json=data)
print(f"Registration Status: {r.status_code}")
print(f"Registration Response: {json.dumps(r.json(), indent=2)}")

# Test login
login_data = {
    "email": "bob@example.com",
    "password": "bobpwd"
}
r2 = requests.post("http://localhost:8000/token", json=login_data)
print(f"\nLogin Status: {r2.status_code}")
print(f"Login Response: {json.dumps(r2.json(), indent=2)}")

# Get token
token = r2.json().get("access_token")
headers = {"Authorization": f"Bearer {token}"}

# Create a task with tags and recurrence
task_data = {
    "title": "Buy groceries",
    "description": "high",
    "tags": "shopping,grocery,urgent",
    "recurrence": "weekly"
}
r3 = requests.post("http://localhost:8000/tasks", json=task_data, headers=headers)
print(f"\nCreate Task Status: {r3.status_code}")
print(f"Task Response: {json.dumps(r3.json(), indent=2)}")

# Get all tasks
r4 = requests.get("http://localhost:8000/tasks", headers=headers)
print(f"\nGet Tasks Status: {r4.status_code}")
print(f"Tasks Response: {json.dumps(r4.json(), indent=2)}")
