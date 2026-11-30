"""Target host parsing, CIDR expansion, and DNS resolution."""

from __future__ import annotations

import ipaddress
import socket

from port_scanner.models import ResolvedTarget


def _resolve_hostname(hostname: str) -> str:
    """Resolve a hostname to an IPv4 address, raising ValueError on failure."""
    try:
        addr_info = socket.getaddrinfo(hostname, None, family=socket.AF_INET, type=socket.SOCK_STREAM)
    except socket.gaierror as exc:
        raise ValueError(f"DNS resolution failed for '{hostname}': {exc}") from exc

    if not addr_info:
        raise ValueError(f"DNS resolution returned no IPv4 addresses for '{hostname}'.")

    return str(addr_info[0][4][0])


def parse_targets(target_spec: str) -> list[ResolvedTarget]:
    """Parse a comma-separated list of IPs, hostnames, or CIDR blocks.

    Examples:
        "127.0.0.1"
        "scanme.nmap.org"
        "192.168.1.0/30"
        "127.0.0.1,localhost"
    """
    if not target_spec or not target_spec.strip():
        raise ValueError("Target specification cannot be empty.")

    resolved: list[ResolvedTarget] = []
    seen_ips: set[str] = set()

    for raw_token in target_spec.split(","):
        token = raw_token.strip()
        if not token:
            raise ValueError(f"Invalid target specification '{target_spec}': empty segment.")

        if "/" in token:
            try:
                network = ipaddress.ip_network(token, strict=False)
            except ValueError as exc:
                raise ValueError(f"Invalid CIDR range '{token}': {exc}") from exc

            if network.version != 4:
                raise ValueError(f"Only IPv4 CIDR ranges are currently supported: '{token}'.")

            hosts = [network.network_address] if network.num_addresses == 1 else list(network.hosts())
            if not hosts:
                raise ValueError(f"CIDR range '{token}' contains no usable host addresses.")

            for addr in hosts:
                ip_str = str(addr)
                if ip_str not in seen_ips:
                    seen_ips.add(ip_str)
                    resolved.append(ResolvedTarget(original=ip_str, ip=ip_str))
            continue

        # Check if token is already a valid IPv4 (or IPv6) address.
        try:
            ip_obj = ipaddress.ip_address(token)
        except ValueError:
            ip_obj = None

        if ip_obj is not None:
            if ip_obj.version != 4:
                raise ValueError(f"Only IPv4 addresses are currently supported: '{token}'.")
            ip_str = str(ip_obj)
            if ip_str not in seen_ips:
                seen_ips.add(ip_str)
                resolved.append(ResolvedTarget(original=token, ip=ip_str))
            continue

        ip_str = _resolve_hostname(token)
        if ip_str not in seen_ips:
            seen_ips.add(ip_str)
            resolved.append(ResolvedTarget(original=token, ip=ip_str))

    return resolved
