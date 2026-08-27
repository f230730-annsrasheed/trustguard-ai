from app.services.preprocessing import mask_pii, parse_messages


def test_parses_supported_formats_and_chronology():
    messages = parse_messages("[10:30 PM] Alex: Hello\nSam - Hi there\nAlex: How are you?")
    assert [m.id for m in messages] == ["m1", "m2", "m3"]
    assert messages[0].timestamp == "10:30 PM"
    assert messages[1].speaker == "Sam"


def test_masks_pii_and_sensitive_query():
    masked = mask_pii("Email me@example.com, call +1 415 555 1234, account 1234567890 https://x.test/path?token=secret")
    assert "me@example.com" not in masked
    assert "1234567890" not in masked
    assert "token=secret" not in masked
    assert "[EMAIL REDACTED]" in masked
