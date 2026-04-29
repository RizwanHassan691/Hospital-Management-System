import pytest
from unittest.mock import MagicMock
from app.services.auth import AuthService

@pytest.fixture
def auth_service(mocker):
    service = AuthService()
    # Mock the database service inside auth service
    service.db = MagicMock()
    return service

def test_login_success(auth_service):
    # Setup mock
    auth_service.db.fetch_one.return_value = {'id': 1, 'username': 'admin', 'role': 'admin'}

    success, result = auth_service.login('admin', 'admin123')

    assert success is True
    assert result.username == 'admin'
    assert result.role == 'admin'
    auth_service.db.fetch_one.assert_called_once()

def test_login_failure(auth_service):
    # Setup mock to return None
    auth_service.db.fetch_one.return_value = None

    success, result = auth_service.login('admin', 'wrongpass')

    assert success is False
    assert result == "Invalid username or password."

def test_login_empty_credentials(auth_service):
    success, result = auth_service.login('', '')

    assert success is False
    assert result == "Username and Password are required."
