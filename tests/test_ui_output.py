import time
from keyboard_visualizer.config import AppConfig
from keyboard_visualizer.models import KeyEvent, EventType, KeyCategory
from keyboard_visualizer.ui_output import ConsoleRenderer

def test_console_renderer_banner(capsys):
    """Verify that render_banner outputs a structured table layout."""
    config = AppConfig(enable_colors=False)
    renderer = ConsoleRenderer(config)
    
    renderer.render_banner()
    captured = capsys.readouterr()
    
    assert "KEYBOARD EVENT VISUALIZER" in captured.out
    assert "TIMESTAMP" in captured.out
    assert "EVENT" in captured.out
    assert "KEY" in captured.out

def test_console_renderer_event_press(capsys):
    """Verify that a key press event prints correctly with metadata."""
    config = AppConfig(enable_colors=False)
    renderer = ConsoleRenderer(config)
    
    event = KeyEvent(
        key_name="a",
        event_type=EventType.PRESS,
        vk_code=65,
        scan_code=30,
        key_category=KeyCategory.ALPHANUMERIC,
        wall_time=time.time()
    )
    
    renderer.render_event(event)
    captured = capsys.readouterr()
    
    assert "PRESS" in captured.out
    assert "a" in captured.out
    assert "65" in captured.out
    assert "0x1E" in captured.out
    assert "Alphanumeric" in captured.out

def test_console_renderer_event_release(capsys):
    """Verify that key release event works and respects the show_release_events setting."""
    # 1. show_release_events = True
    config_show = AppConfig(enable_colors=False, show_release_events=True)
    renderer_show = ConsoleRenderer(config_show)
    
    event = KeyEvent(
        key_name="a",
        event_type=EventType.RELEASE,
        vk_code=65,
        scan_code=30,
        key_category=KeyCategory.ALPHANUMERIC,
        wall_time=time.time()
    )
    
    renderer_show.render_event(event)
    captured_show = capsys.readouterr()
    assert "RELEASE" in captured_show.out
    assert "a" in captured_show.out
    
    # 2. show_release_events = False
    config_hide = AppConfig(enable_colors=False, show_release_events=False)
    renderer_hide = ConsoleRenderer(config_hide)
    
    renderer_hide.render_event(event)
    captured_hide = capsys.readouterr()
    assert captured_hide.out == ""

def test_console_renderer_shutdown_message(capsys):
    """Verify that renderer outputs shutdown messages correctly."""
    config = AppConfig(enable_colors=False)
    renderer = ConsoleRenderer(config)
    
    renderer.render_shutdown()
    captured = capsys.readouterr()
    assert "ESC pressed" in captured.out
