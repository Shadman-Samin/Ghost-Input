import time
from keyboard_visualizer.models import KeyEvent, EventType, KeyCategory

def test_key_event_creation():
    """Verify that a KeyEvent is initialized with the correct values and categories."""
    event = KeyEvent(
        key_name="a",
        event_type=EventType.PRESS,
        vk_code=65,
        scan_code=30,
        key_category=KeyCategory.ALPHANUMERIC
    )
    
    assert event.key_name == "a"
    assert event.event_type == EventType.PRESS
    assert event.vk_code == 65
    assert event.scan_code == 30
    assert event.key_category == KeyCategory.ALPHANUMERIC
    assert isinstance(event.timestamp, float)
    assert isinstance(event.wall_time, float)

def test_key_event_defaults():
    """Verify that default values are set for optional parameters."""
    event = KeyEvent(
        key_name="esc",
        event_type=EventType.RELEASE
    )
    
    assert event.key_name == "esc"
    assert event.event_type == EventType.RELEASE
    assert event.vk_code is None
    assert event.scan_code is None
    assert event.key_category == KeyCategory.SPECIAL
    assert event.timestamp <= time.monotonic()
    assert event.wall_time <= time.time()

def test_enums_str():
    """Verify that string representations of enums work as expected."""
    assert str(EventType.PRESS) == "PRESS"
    assert str(EventType.RELEASE) == "RELEASE"
    assert str(KeyCategory.FUNCTION_KEY) == "Function Key"
    assert str(KeyCategory.ALPHANUMERIC) == "Alphanumeric"

def test_key_event_masking():
    """Verify that to_masked anonymizes alphanumeric keys but keeps special keys intact."""
    alpha_event = KeyEvent(
        key_name="z",
        event_type=EventType.PRESS,
        vk_code=90,
        scan_code=44,
        key_category=KeyCategory.ALPHANUMERIC
    )
    masked_alpha = alpha_event.to_masked()
    assert masked_alpha.key_name == "*"
    assert masked_alpha.vk_code is None
    assert masked_alpha.scan_code is None
    assert masked_alpha.key_category == KeyCategory.ALPHANUMERIC
    
    special_event = KeyEvent(
        key_name="shift",
        event_type=EventType.PRESS,
        vk_code=16,
        scan_code=42,
        key_category=KeyCategory.MODIFIER
    )
    masked_special = special_event.to_masked()
    assert masked_special.key_name == "shift"
    assert masked_special.vk_code == 16
    assert masked_special.scan_code == 42
    assert masked_special.key_category == KeyCategory.MODIFIER
