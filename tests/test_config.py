import logging
from keyboard_visualizer.config import AppConfig

def test_app_config_defaults():
    """Verify that default config parameters are correct."""
    config = AppConfig.default()
    assert config.exit_key == "esc"
    assert config.log_level == logging.INFO
    assert config.top_keys_count == 10
    assert config.enable_colors is True
    assert config.show_release_events is True
    assert config.save_to_file is True

def test_app_config_custom():
    """Verify that custom config values can be passed."""
    config = AppConfig(
        exit_key="space",
        log_level=logging.DEBUG,
        top_keys_count=5,
        enable_colors=False,
        show_release_events=False,
        save_to_file=False
    )
    assert config.exit_key == "space"
    assert config.log_level == logging.DEBUG
    assert config.top_keys_count == 5
    assert config.enable_colors is False
    assert config.show_release_events is False
    assert config.save_to_file is False
