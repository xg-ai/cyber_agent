"""Network security tools: WHOIS, DNS lookup, SSL certificate check."""

import json
import socket
import ssl
import subprocess
from datetime import datetime


def _whois_lookup(domain: str) -> str:
    """Perform WHOIS lookup on a domain."""
    try:
        import whois
        w = whois.whois(domain)
        result = {
            "domain": domain,
            "registrar": w.registrar,
            "creation_date": str(w.creation_date),
            "expiration_date": str(w.expiration_date),
            "name_servers": w.name_servers,
            "status": w.status,
            "emails": w.emails,
        }
        return json.dumps(result, ensure_ascii=False, indent=2, default=str)
    except Exception as e:
        return json.dumps({"error": f"WHOIS lookup failed: {str(e)}"})


def _dns_lookup(domain: str, record_type: str = "A") -> str:
    """Query DNS records for a domain."""
    try:
        import dns.resolver
        answers = dns.resolver.resolve(domain, record_type)
        records = [str(r) for r in answers]
        return json.dumps({
            "domain": domain,
            "record_type": record_type,
            "records": records,
            "count": len(records)
        }, ensure_ascii=False, indent=2)
    except dns.resolver.NXDOMAIN:
        return json.dumps({"error": f"Domain '{domain}' does not exist"})
    except dns.resolver.NoAnswer:
        return json.dumps({"domain": domain, "record_type": record_type, "records": [], "message": "No records found"})
    except Exception as e:
        return json.dumps({"error": f"DNS lookup failed: {str(e)}"})


def _ssl_cert_check(hostname: str, port: int = 443) -> str:
    """Check SSL/TLS certificate details for a host."""
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((hostname, port), timeout=10) as sock:
            with ctx.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert()

        not_before = cert.get("notBefore", "")
        not_after = cert.get("notAfter", "")

        # Parse dates
        import datetime as dt_mod
        try:
            # Handle different date formats
            for fmt in ["%b %d %H:%M:%S %Y %Z", "%b %d %H:%M:%S %Y GMT"]:
                try:
                    expiry = dt_mod.datetime.strptime(not_after, fmt)
                    days_left = (expiry - dt_mod.datetime.now()).days
                    break
                except (ValueError, TypeError):
                    days_left = "unknown"
        except Exception:
            days_left = "unknown"

        result = {
            "hostname": hostname,
            "port": port,
            "subject": dict(x[0] for x in cert.get("subject", [])),
            "issuer": dict(x[0] for x in cert.get("issuer", [])),
            "valid_from": not_before,
            "valid_until": not_after,
            "days_remaining": days_left,
            "san": [x[1] for x in cert.get("subjectAltName", [])],
            "version": cert.get("version"),
        }
        return json.dumps(result, ensure_ascii=False, indent=2, default=str)
    except socket.timeout:
        return json.dumps({"error": f"Connection to {hostname}:{port} timed out"})
    except Exception as e:
        return json.dumps({"error": f"SSL certificate check failed: {str(e)}"})


def register_network_tools(registry):
    registry.register(
        name="whois_lookup",
        description="Perform WHOIS lookup on a domain to get registration information: registrar, creation/expiration dates, name servers, and contact emails. Useful for domain reconnaissance and threat intelligence.",
        parameters={
            "type": "object",
            "properties": {
                "domain": {
                    "type": "string",
                    "description": "The domain name to look up (e.g., 'example.com')"
                }
            },
            "required": ["domain"]
        },
        func=_whois_lookup,
        category="network"
    )

    registry.register(
        name="dns_lookup",
        description="Query DNS records for a domain. Supports record types: A (IPv4), AAAA (IPv6), MX (mail), NS (name server), TXT (text), CNAME (alias), SOA (authority). Use for DNS reconnaissance.",
        parameters={
            "type": "object",
            "properties": {
                "domain": {
                    "type": "string",
                    "description": "The domain name to query"
                },
                "record_type": {
                    "type": "string",
                    "enum": ["A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"],
                    "description": "DNS record type to query"
                }
            },
            "required": ["domain", "record_type"]
        },
        func=_dns_lookup,
        category="network"
    )

    registry.register(
        name="ssl_cert_check",
        description="Check SSL/TLS certificate details: validity period, issuer, subject, Subject Alternative Names (SANs), and days until expiration.",
        parameters={
            "type": "object",
            "properties": {
                "hostname": {
                    "type": "string",
                    "description": "Hostname to check SSL certificate for"
                },
                "port": {
                    "type": "integer",
                    "description": "Port number (default: 443)"
                }
            },
            "required": ["hostname"]
        },
        func=_ssl_cert_check,
        category="network"
    )
