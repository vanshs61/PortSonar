"""Unit tests for CLI argument parsing and validation."""

from port_scanner.cli import main


def test_cli_invalid_port_returns_exit_code_2():
    assert main(["127.0.0.1", "-p", "99999"]) == 2


def test_cli_invalid_output_format_returns_exit_code_2():
    assert main(["127.0.0.1", "-p", "80", "-o", "scan.xml"]) == 2


def test_cli_invalid_threads_returns_exit_code_2():
    assert main(["127.0.0.1", "-p", "80", "-t", "0"]) == 2
