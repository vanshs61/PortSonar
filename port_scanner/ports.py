"""Port specification parsing, top common ports, and service name lookup."""

from __future__ import annotations

import socket

MIN_PORT = 1
MAX_PORT = 65535

# Curated top 50 commonly exposed TCP ports.
TOP_COMMON_PORTS: list[int] = [
    21, 22, 23, 25, 53, 80, 110, 111, 135, 139,
    143, 161, 389, 443, 445, 465, 514, 587, 636, 873,
    993, 995, 1080, 1433, 1521, 1723, 2049, 2181, 2375, 2376,
    3000, 3306, 3389, 4369, 5000, 5432, 5601, 5672, 5900, 6379,
    6443, 7001, 8000, 8080, 8443, 8888, 9000, 9090, 9200, 27017,
]

_COMMON_SERVICE_FALLBACK: dict[int, str] = {
    21: "ftp",
    22: "ssh",
    23: "telnet",
    25: "smtp",
    53: "dns",
    80: "http",
    110: "pop3",
    111: "rpcbind",
    135: "msrpc",
    139: "netbios-ssn",
    143: "imap",
    161: "snmp",
    389: "ldap",
    443: "https",
    445: "microsoft-ds",
    465: "smtps",
    587: "submission",
    636: "ldaps",
    993: "imaps",
    995: "pop3s",
    1080: "socks",
    1433: "mssql",
    1521: "oracle",
    1723: "pptp",
    2049: "nfs",
    2375: "docker",
    2376: "docker-tls",
    3000: "http-dev",
    3306: "mysql",
    3389: "rdp",
    5000: "upnp/http",
    5432: "postgresql",
    5601: "kibana",
    5672: "amqp",
    5900: "vnc",
    6379: "redis",
    6443: "kubernetes-api",
    8000: "http-alt",
    8080: "http-proxy",
    8443: "https-alt",
    8888: "http-alt",
    9000: "cslistener",
    9090: "prometheus",
    9200: "elasticsearch",
    27017: "mongodb",
}


def _validate_port(port: int) -> int:
    if not (MIN_PORT <= port <= MAX_PORT):
        raise ValueError(f"Port {port} is out of valid range ({MIN_PORT}-{MAX_PORT}).")
    return port


def parse_ports(port_spec: str | None, top_ports: bool = False) -> list[int]:
    """Parse a port specification string into a sorted list of unique TCP ports.

    Supports single ports ("80"), ranges ("1-1024"), comma-separated lists
    ("22,80,443,8000-8010"), or top common ports when `top_ports=True` or
    `port_spec` is None.
    """
    if top_ports and port_spec:
        raise ValueError("Cannot combine -p/--ports with --top-ports; choose one.")

    if top_ports or port_spec is None or not port_spec.strip():
        if port_spec is not None and not port_spec.strip():
            raise ValueError("Port specification cannot be empty.")
        return sorted(TOP_COMMON_PORTS)

    ports: set[int] = set()
    for raw_token in port_spec.split(","):
        token = raw_token.strip()
        if not token:
            raise ValueError(f"Invalid port specification '{port_spec}': empty segment.")

        if "-" in token:
            parts = token.split("-")
            if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
                raise ValueError(f"Invalid port range '{token}'. Expected format 'start-end'.")
            try:
                start = int(parts[0].strip())
                end = int(parts[1].strip())
            except ValueError as exc:
                raise ValueError(f"Port range '{token}' must contain integers.") from exc
            _validate_port(start)
            _validate_port(end)
            if start > end:
                raise ValueError(f"Invalid port range '{token}': start ({start}) > end ({end}).")
            ports.update(range(start, end + 1))
        else:
            try:
                port = int(token)
            except ValueError as exc:
                raise ValueError(f"Invalid port '{token}': must be an integer.") from exc
            ports.add(_validate_port(port))

    return sorted(ports)


def lookup_service(port: int) -> str:
    """Return the well-known TCP service name for a port, or 'unknown'."""
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return _COMMON_SERVICE_FALLBACK.get(port, "unknown")
