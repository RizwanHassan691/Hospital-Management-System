import pytest
import tkinter as tk
from unittest.mock import MagicMock
from app.views.login import LoginView
from app.services.auth import AuthService

@pytest.fixture
def app_root():
    root = tk.Tk()
    root.show_dashboard = MagicMock()
    yield root
    root.destroy()

def test_login_view_initialization(app_root):
    view = LoginView(app_root)
    assert view.user_entry is not None
    assert view.pass_entry is not None

def test_handle_login_empty(app_root, mocker):
    view = LoginView(app_root)
    # Mock messagebox to avoid popup during test
    mock_showerror = mocker.patch('tkinter.messagebox.showerror')
    
    view.handle_login()
    
    mock_showerror.assert_called_once_with("Error", "Please enter both username and password")

def test_handle_login_success(app_root, mocker):
    view = LoginView(app_root)
    view.user_entry.insert(0, "admin")
    view.pass_entry.insert(0, "admin123")

    mock_user = MagicMock()
    mock_user.username = "admin"
    mocker.patch.object(view.auth_service, 'login', return_value=(True, mock_user))
    mocker.patch('tkinter.messagebox.showinfo')

    view.handle_login()

    app_root.show_dashboard.assert_called_once_with(mock_user)
