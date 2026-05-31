import os
import unittest.mock as mock
from keyboard_visualizer.main import main
from keyboard_visualizer.config import AppConfig

def test_main_summary_file_saving(mocker):
    """Test that main's print_summary saves the session log if enabled."""
    # Mocking standard items to let main run instantly or mock its main execution blocks
    # We want to test the print_summary function.
    # In main(), atexit.register registers print_summary.
    # Instead of running the full listener.join which blocks, we can mock Listener.
    
    mock_listener = mocker.patch("keyboard_visualizer.main.Listener")
    # Make Listener context manager exit immediately without blocking
    mock_listener.return_value.__enter__.return_value = mocker.Mock()
    
    # Mock config defaults so that save_to_file is True
    mock_config = AppConfig(save_to_file=True)
    mocker.patch("keyboard_visualizer.config.AppConfig.default", return_value=mock_config)
    
    # Mock open and os.path.join
    mock_open = mocker.patch("builtins.open", mocker.mock_open())
    mocker.patch("os.path.abspath", return_value="/mocked/path")
    mocker.patch("os.path.dirname", return_value="/mocked")
    mock_makedirs = mocker.patch("os.makedirs")
    
    # Run main
    main()
    
    # Verify makedirs and open were called to write the file since save_to_file is True
    expected_path = os.path.join("/mocked", "session_logs")
    mock_makedirs.assert_called_with(expected_path, exist_ok=True)
    mock_open.assert_called()
    # First argument of the first call to open is the filepath
    args, kwargs = mock_open.call_args
    assert "session_log_" in args[0]
    assert args[1] == "w"

def test_main_summary_file_saving_disabled(mocker):
    """Test that main's print_summary does not save the session log if disabled."""
    mock_listener = mocker.patch("keyboard_visualizer.main.Listener")
    mock_listener.return_value.__enter__.return_value = mocker.Mock()
    
    mock_config = AppConfig(save_to_file=False)
    mocker.patch("keyboard_visualizer.config.AppConfig.default", return_value=mock_config)
    
    mock_open = mocker.patch("builtins.open", mocker.mock_open())
    
    main()
    
    # Verify open was not called
    mock_open.assert_not_called()
