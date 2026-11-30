"""Unit tests for port specification parsing and service lookup."""

import pytest

from port_scanner.ports import TOP_COMMON_PORTS, lookup_service, parse_ports


def test_parse_single_port():
    assert parse_ports("80") == [80]


def test_parse_port_range():
    assert parse_ports("20-23") == [20, 21, 22, 23]


def test_parse_comma_list_and_deduplication():
    assert parse_ports("443, 22, 80, 22, 8000-8002") == [22, 80, 443, 8000, 8001, 8002]


def test_parse_top_ports_default_and_flag():
    assert parse_ports(None) == sorted(TOP_COMMON_PORTS)
    assert parse_ports(None, top_ports=True) == sorted(TOP_COMMON_PORTS)


def test_parse_ports_conflict_raises():
    with pytest.raises(ValueError, match="Cannot combine"):
        parse_ports("80", top_ports=True)


@pytest.mark.parametrize(
    "bad_spec",
    [
        "",
        "   ",
        "0",
        "65536",
        "abc",
        "100-50",
        "1-70000",
        "80-",
        "-80",
        "22,,80",
        "22-25-30",
    ],
)
def test_parse_ports_invalid(bad_spec: str):
    with pytest.raises(ValueError):
        parse_ports(bad_spec)


def test_lookup_service():
    assert lookup_service(80) == "http"
    assert lookup_service(443) in {"https", "http-alt"}  # OS-dependent service db
    assert lookup_service(3306) == "mysql"
    assert lookup_service(65432) == "unknown"
