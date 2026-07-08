from whospoke.models import format_clock, format_timestamp


def test_format_timestamp_zero():
    assert format_timestamp(0.0) == "00:00.00"


def test_format_timestamp_spec_example():
    assert format_timestamp(4.21) == "00:04.21"
    assert format_timestamp(6.55) == "00:06.55"


def test_format_timestamp_minutes():
    assert format_timestamp(65.5) == "01:05.50"


def test_format_timestamp_over_an_hour():
    assert format_timestamp(75 * 60 + 1.5) == "75:01.50"


def test_format_timestamp_negative_clamped():
    assert format_timestamp(-1.0) == "00:00.00"


def test_format_clock():
    assert format_clock(0) == "00:00:00"
    assert format_clock(59) == "00:00:59"
    assert format_clock(3661) == "01:01:01"
