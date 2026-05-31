import time
from keyboard_visualizer.models import KeyEvent, EventType, KeyCategory
from keyboard_visualizer.statistics import SessionStatistics

def test_statistics_recording():
    """Verify that statistics record presses and releases correctly."""
    stats = SessionStatistics()
    
    event1 = KeyEvent(key_name="a", event_type=EventType.PRESS, key_category=KeyCategory.ALPHANUMERIC)
    event2 = KeyEvent(key_name="a", event_type=EventType.RELEASE, key_category=KeyCategory.ALPHANUMERIC)
    event3 = KeyEvent(key_name="shift", event_type=EventType.PRESS, key_category=KeyCategory.MODIFIER)
    event4 = KeyEvent(key_name="b", event_type=EventType.PRESS, key_category=KeyCategory.ALPHANUMERIC)

    stats.record_event(event1)
    stats.record_event(event2)
    stats.record_event(event3)
    stats.record_event(event4)

    assert stats.total_presses == 3
    assert stats.total_releases == 1
    
    # Check key frequencies
    freq = stats.most_frequent_keys()
    assert len(freq) == 3
    # Check counts ('a': 1, 'shift': 1, 'b': 1)
    # The order will be sorted by frequency first, then insertion or arbitrary, but they all have count 1
    freq_dict = dict(freq)
    assert freq_dict["a"] == 1
    assert freq_dict["shift"] == 1
    assert freq_dict["b"] == 1

def test_statistics_most_frequent():
    """Verify that the most frequent keys logic returns the top N keys in order."""
    stats = SessionStatistics()
    
    # 3 presses of 'a', 2 of 'b', 1 of 'c'
    for _ in range(3):
        stats.record_event(KeyEvent(key_name="a", event_type=EventType.PRESS))
    for _ in range(2):
        stats.record_event(KeyEvent(key_name="b", event_type=EventType.PRESS))
    stats.record_event(KeyEvent(key_name="c", event_type=EventType.PRESS))
    
    top = stats.most_frequent_keys(n=2)
    assert len(top) == 2
    assert top[0] == ("a", 3)
    assert top[1] == ("b", 2)

def test_statistics_category_breakdown():
    """Verify key category breakdown statistics."""
    stats = SessionStatistics()
    
    stats.record_event(KeyEvent(key_name="a", event_type=EventType.PRESS, key_category=KeyCategory.ALPHANUMERIC))
    stats.record_event(KeyEvent(key_name="shift", event_type=EventType.PRESS, key_category=KeyCategory.MODIFIER))
    stats.record_event(KeyEvent(key_name="ctrl", event_type=EventType.PRESS, key_category=KeyCategory.MODIFIER))
    
    breakdown = dict(stats.category_breakdown())
    assert breakdown["Alphanumeric"] == 1
    assert breakdown["Modifier"] == 2

def test_keys_per_minute(mocker):
    """Verify that keys per minute computes correctly using mocked duration."""
    stats = SessionStatistics()
    
    # Mock duration by patching session duration or monotonic
    mocker.patch.object(SessionStatistics, "session_duration_seconds", new_callable=mocker.PropertyMock, return_value=30.0)
    
    for _ in range(10):
        stats.record_event(KeyEvent(key_name="x", event_type=EventType.PRESS))
        
    # 10 keys in 30 seconds = 20 keys per minute
    assert stats.keys_per_minute == 20.0

def test_generate_summary():
    """Verify that summary output contains expected sections including chronological history."""
    stats = SessionStatistics()
    stats.record_event(KeyEvent(key_name="a", event_type=EventType.PRESS, key_category=KeyCategory.ALPHANUMERIC))
    stats.record_event(KeyEvent(key_name="shift", event_type=EventType.RELEASE, key_category=KeyCategory.MODIFIER))
    
    summary = stats.generate_summary()
    assert "SESSION SUMMARY" in summary
    assert "Total key presses ..... 1" in summary
    assert "Total key releases .... 1" in summary
    assert "TOP KEYS" in summary
    assert "a" in summary
    assert "KEY CATEGORIES" in summary
    assert "Alphanumeric" in summary
    
    # Check history presence
    assert "CHRONOLOGICAL EVENT HISTORY" in summary
    assert "PRESS" in summary
    assert "RELEASE" in summary
    # Alphanumeric 'a' should be present unmasked
    assert "a" in summary
    # Special/Modifier keys like 'shift' should remain unmasked
    assert "shift" in summary
