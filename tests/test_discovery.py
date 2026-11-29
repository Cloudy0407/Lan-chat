"""Tests for HELLO packet building and parsing in discovery.py."""

import pytest

from discovery import make_hello, parse_hello


@pytest.mark.parametrize(
    ("packet", "expected"),
    [
        pytest.param(b"HELLO|Minh|6000|online", ("Minh", 6000, "online"), id="online"),
        pytest.param(b"HELLO|Minh|6000|away", ("Minh", 6000, "away"), id="away"),
        pytest.param(
            b"HELLO|Minh Anh|6000|online", ("Minh Anh", 6000, "online"), id="space inside"
        ),
        pytest.param("HELLO|Kỳ|6000|online".encode(), ("Kỳ", 6000, "online"), id="vietnamese"),
        pytest.param(
            f"HELLO|{'a' * 32}|6000|online".encode(), ("a" * 32, 6000, "online"), id="name 32 bytes"
        ),
        pytest.param(b"HELLO|Minh|1|online", ("Minh", 1, "online"), id="port 1"),
        pytest.param(b"HELLO|Minh|65535|online", ("Minh", 65535, "online"), id="port 65535"),
    ],
)
def test_valid_packets(packet, expected):
    assert parse_hello(packet) == expected


@pytest.mark.parametrize(
    "packet",
    [
        pytest.param(b"\xff\xfe", id="not utf-8"),
        pytest.param(b"", id="empty"),
        pytest.param(b"abc", id="garbage"),
        pytest.param(b"HELLO|Minh|6000", id="too few fields"),
        pytest.param(b"HELLO|Minh|6000|online|x", id="too many fields"),
        pytest.param(b"HI|Minh|6000|online", id="wrong type"),
        pytest.param(b"hello|Minh|6000|online", id="type is case sensitive"),
        pytest.param(b"HELLO|Mi|nh|6000|online", id="pipe in name"),
        pytest.param(b"HELLO||6000|online", id="empty name"),
        pytest.param(b"HELLO| Minh|6000|online", id="leading space"),
        pytest.param(b"HELLO|Minh |6000|online", id="trailing space"),
        pytest.param(b"HELLO|Minh  Anh|6000|online", id="double space"),
        pytest.param(f"HELLO|{'a' * 33}|6000|online".encode(), id="name 33 bytes"),
        pytest.param(f"HELLO|{'ỳ' * 11}|6000|online".encode(), id="11 chars but 33 bytes"),
        pytest.param(b"HELLO|Minh|abc|online", id="port not a number"),
        pytest.param(b"HELLO|Minh||online", id="empty port"),
        pytest.param(b"HELLO|Minh|0|online", id="port 0"),
        pytest.param(b"HELLO|Minh|-1|online", id="negative port"),
        pytest.param(b"HELLO|Minh|65536|online", id="port too large"),
        pytest.param(b"HELLO|Minh|6000|busy", id="unknown status"),
        pytest.param(b"HELLO|Minh|6000|ONLINE", id="status is case sensitive"),
        pytest.param(b"HELLO|Minh|6000|", id="empty status"),
    ],
)
def test_invalid_packets_return_none(packet):
    assert parse_hello(packet) is None


@pytest.mark.parametrize("port_text", [" 6000", "+6000", "6_000", "6_000", "６０００"])
def test_port_must_be_plain_digits(port_text):
    assert parse_hello(f"HELLO|Minh|{port_text}|online".encode()) is None


def test_make_hello_round_trip():
    packet = make_hello("Minh Anh", 6000, "away")
    assert parse_hello(packet) == ("Minh Anh", 6000, "away")
