from getpass import getpass
from fastapi.testclient import TestClient
from server.main import app

email = input("Admin email: ")
password = getpass("Admin password: ")

client = TestClient(app)

for endpoint in [
    "/api/documents/1/preview",
    "/api/documents/1/download",
]:
    response = client.get(endpoint)
    assert response.status_code in (401, 403), (
        f"Unauthenticated access failed: {endpoint}: "
        f"{response.status_code}"
    )

print("Unauthenticated access protection: PASSED")

login = client.post(
    "/api/auth/login",
    json={"email": email, "password": password},
)

assert login.status_code == 200, (
    f"Login failed: {login.status_code} - {login.text}"
)

headers = {
    "Authorization": f"Bearer {login.json()['access_token']}"
}

print("Admin login: PASSED")

preview = client.get(
    "/api/documents/1/preview",
    headers=headers,
)

assert preview.status_code == 200, (
    f"Preview failed: {preview.status_code} - {preview.text}"
)

print("Preview: PASSED")

download = client.get(
    "/api/documents/1/download",
    headers=headers,
)

assert download.status_code == 200, (
    f"Download failed: {download.status_code} - {download.text}"
)

print("Download: PASSED")

assert preview.content == download.content
print("File content consistency: PASSED")
print("\nALL FILE DELIVERY TESTS PASSED")