import pytest
from unittest.mock import MagicMock
from app.services.db import Database

@pytest.fixture
def db_service():
    # Since Database is a Singleton, we need to carefully mock its methods for testing
    db = Database()
    db.connection = MagicMock()
    return db

def test_database_singleton():
    db1 = Database()
    db2 = Database()
    assert db1 is db2

def test_db_fetch_all_success(db_service, mocker):
    mocker.patch.object(db_service, 'get_connection', return_value=MagicMock())
    mock_cursor = MagicMock()
    mock_cursor.fetchall.return_value = [{'id': 1, 'name': 'John'}]
    db_service.get_connection().cursor.return_value = mock_cursor

    result = db_service.fetch_all("SELECT * FROM users")
    
    assert result == [{'id': 1, 'name': 'John'}]
    mock_cursor.execute.assert_called_once_with("SELECT * FROM users")
