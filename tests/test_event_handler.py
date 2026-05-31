from pynput.keyboard import Key, KeyCode
from keyboard_visualizer.event_handler import (
    classify_key,
    _extract_key_name,
    _extract_vk_code,
    _extract_scan_code,
    KeyboardEventHandler
)
from keyboard_visualizer.models import KeyCategory, EventType
from keyboard_visualizer.statistics import SessionStatistics
from keyboard_visualizer.ui_output import ConsoleRenderer

def test_classify_key():
    """Verify that key strings are classified correctly into categories."""
    assert classify_key("shift") == KeyCategory.MODIFIER
    assert classify_key("shift_r") == KeyCategory.MODIFIER
    assert classify_key("alt_l") == KeyCategory.MODIFIER
    assert classify_key("up") == KeyCategory.NAVIGATION
    assert classify_key("home") == KeyCategory.NAVIGATION
    assert classify_key("f5") == KeyCategory.FUNCTION_KEY
    assert classify_key("f12") == KeyCategory.FUNCTION_KEY
    assert classify_key("a") == KeyCategory.ALPHANUMERIC
    assert classify_key("5") == KeyCategory.ALPHANUMERIC
    assert classify_key("space") == KeyCategory.SPECIAL
    assert classify_key("enter") == KeyCategory.SPECIAL

def test_extract_key_name():
    """Verify key name extraction from pynput structures."""
    assert _extract_key_name(Key.esc) == "esc"
    assert _extract_key_name(Key.shift_l) == Key.shift_l.name
    
    char_key = KeyCode.from_char("a")
    assert _extract_key_name(char_key) == "a"
    
    vk_only_key = KeyCode(vk=65)
    assert _extract_key_name(vk_only_key) == "<vk:65>"

def test_extract_vk_code():
    """Verify virtual key code extraction."""
    char_key = KeyCode.from_char("a")
    # By default, KeyCode.from_char("a") might not have a VK set until populated by OS hook.
    assert _extract_vk_code(char_key) is None
    
    vk_key = KeyCode(char="a", vk=65)
    assert _extract_vk_code(vk_key) == 65
    
    vk_only = KeyCode(vk=99)
    assert _extract_vk_code(vk_only) == 99

def test_extract_scan_code_custom_attributes():
    """Verify scan code extraction from custom attributes."""
    class FakeKey:
        def __init__(self, scan):
            self._scan = scan
            
    key = FakeKey(0x1E)
    assert _extract_scan_code(key) == 0x1E

def test_keyboard_event_handler_callbacks(mocker):
    """Verify KeyboardEventHandler press and release callbacks populate stats and trigger rendering."""
    stats = SessionStatistics()
    renderer = mocker.Mock(spec=ConsoleRenderer)
    
    exit_called = False
    def on_exit():
        nonlocal exit_called
        exit_called = True

    handler = KeyboardEventHandler(
        stats=stats,
        renderer=renderer,
        on_exit=on_exit
    )
    
    # 1. Test normal key press
    char_key = KeyCode.from_char("a")
    result = handler.on_press(char_key)
    
    assert result is None
    assert stats.total_presses == 1
    renderer.render_event.assert_called_once()
    
    # 2. Test normal key release
    handler.on_release(char_key)
    assert stats.total_releases == 1
    assert renderer.render_event.call_count == 2
    
    # 3. Test exit key press triggers on_exit callback and returns False
    exit_result = handler.on_press(Key.esc)
    assert exit_result is False
    assert exit_called is True
    renderer.render_shutdown.assert_called_once()
