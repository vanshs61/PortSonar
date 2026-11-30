"""Unit tests for target parsing, CIDR expansion, and DNS resolution."""

import socket
from unittest.mock import patch

import pytest

from port_scanner.targets import parse_targets


def test_parse_single_ip():
    targets = parse_targets("127.0.0.1")
    assert len(targets) == 1
    assert targets[0].original == "127.0.0.1"
    assert targets[0].ip == "127.0.0.1"


def test_parse_cidr_30_and_32():
    targets_30 = parse_targets("192.168.1.0/30")
    assert [t.ip for t in targets_30] == ["192.168.1.1", "192.168.1.2"]

    targets_32 = parse_targets("10.0.0.5/32")
    assert [t.ip for t in targets_32] == ["10.0.0.5"]


def test_parse_multiple_targets_deduplicated():
    targets = parse_targets("127.0.0.1, 10.0.0.1, 127.0.0.1")
    assert [t.ip for t in targets] == ["127.0.0.1", "10.0.0.1"]


def test_parse_hostname_resolution():
    fake_addr = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 0))]
    with patch("port_scanner.targets.socket.getaddrinfo", return_value=fake_addr):
        targets = parse_targets("example.com")
    assert len(targets) == 1
    assert targets[0].original == "example.com"
    assert targets[0].ip == "93.184.216.34"


def test_parse_dns_failure_raises():
    with patch(
        "port_scanner.targets.socket.getaddrinfo",
        side_effect=socket.gaierror("Name or service not known"),
    ):
        with pytest.raises(ValueError, match="DNS resolution failed"):
            parse_targets("nonexistent.invalid")


@pytest.mark.parametrize(
    "bad_target",
    [
        "",
        "   ",
        "127.0.0.1,,127.0.0.2",
        "192.168.1.0/99",
        "::1",
        "2001:db8::/32",
    ],
)
def test_parse_targets_invalid(bad_target: str):
    with pytest.raises(ValueError):
        parse_targets(bad_target)
