"""Web security tools: URL analyzer, HTTP header checker."""

import json
import re
import socket
from urllib.parse import urlparse


def _url_analyzer(url: str) -> str:
    """Analyze a URL for security concerns."""
    issues = []
    info = {}

    try:
        parsed = urlparse(url)
    except Exception:
        return json.dumps({"error": "Invalid URL format"})

    info["scheme"] = parsed.scheme
    info["hostname"] = parsed.hostname
    info["port"] = parsed.port
    info["path"] = parsed.path
    info["query"] = parsed.query
    info["fragment"] = parsed.fragment

    # Scheme check
    if parsed.scheme not in ("http", "https"):
        issues.append(f"Non-standard scheme: {parsed.scheme}")
    elif parsed.scheme == "http":
        issues.append("Using HTTP (not encrypted). Recommend HTTPS.")

    # IP address check
    if parsed.hostname:
        ip_pattern = re.compile(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$")
        if ip_pattern.match(parsed.hostname):
            info["is_ip"] = True
            issues.append("URL uses IP address instead of domain name (suspicious)")
        else:
            info["is_ip"] = False

        # Lookalike domain detection
        suspicious_tlds = [".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top", ".cn.com"]
        for tld in suspicious_tlds:
            if parsed.hostname.endswith(tld):
                issues.append(f"Suspicious TLD: {tld}")

        # Common brand spoofing patterns
        brand_patterns = [
            (r"paypa(l|1)", "PayPal"),
            (r"(g|9)oo(g|0)le", "Google"),
            (r"faceb(oo|0)k", "Facebook"),
            (r"micr(o|0)s(o|0)ft", "Microsoft"),
            (r"amaz(o|0)n", "Amazon"),
            (r"app(l|1)e", "Apple"),
        ]
        for pattern, brand in brand_patterns:
            if re.search(pattern, parsed.hostname, re.IGNORECASE):
                issues.append(f"Possible {brand} brand spoofing detected")

    # Query parameter injection checks
    if parsed.query:
        params = parsed.query.split("&")
        info["param_count"] = len(params)
        dangerous_params = [
            "redirect", "url", "return", "next", "target", "redir",
            "callback", "cb", "jsonp", "eval", "exec", "cmd", "command",
        ]
        for p in params:
            param_name = p.split("=")[0].lower() if "=" in p else p.lower()
            if param_name in dangerous_params:
                issues.append(f"Potentially dangerous parameter: '{param_name}' (may indicate open redirect or injection)")

    # Path analysis
    dangerous_paths = ["/admin", "/wp-admin", "/phpmyadmin", "/.git", "/.env", "/config", "/backup"]
    for dp in dangerous_paths:
        if parsed.path.lower().startswith(dp):
            issues.append(f"Exposed sensitive path: {dp}")

    info["security_issues"] = issues if issues else ["No obvious security issues detected"]
    info["risk_level"] = "HIGH" if len(issues) >= 3 else ("MEDIUM" if issues else "LOW")

    return json.dumps(info, ensure_ascii=False, indent=2)


def _headers_analyzer(url: str) -> str:
    """Check HTTP security headers for a URL."""
    try:
        import urllib.request
        import ssl as ssl_mod

        # Ignore SSL errors for analysis purposes
        ctx = ssl_mod.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl_mod.CERT_NONE

        req = urllib.request.Request(url, headers={"User-Agent": "ShadowMind-Security-Scanner/1.0"})
        try:
            response = urllib.request.urlopen(req, timeout=10, context=ctx)
            headers = dict(response.headers)
            status_code = response.getcode()
        except urllib.error.HTTPError as e:
            headers = dict(e.headers)
            status_code = e.code
        except Exception as e:
            return json.dumps({"error": f"Failed to fetch URL: {str(e)}"})

        # Security headers checklist
        security_headers = {
            "Strict-Transport-Security": {
                "present": "Strict-Transport-Security" in headers,
                "recommendation": "Enforce HTTPS with HSTS: max-age=31536000; includeSubDomains",
                "severity": "high",
            },
            "Content-Security-Policy": {
                "present": "Content-Security-Policy" in headers,
                "recommendation": "Define CSP to prevent XSS and data injection attacks",
                "severity": "high",
            },
            "X-Frame-Options": {
                "present": "X-Frame-Options" in headers,
                "recommendation": "Prevent clickjacking: DENY or SAMEORIGIN",
                "severity": "medium",
            },
            "X-Content-Type-Options": {
                "present": "X-Content-Type-Options" in headers,
                "recommendation": "Prevent MIME-type sniffing: nosniff",
                "severity": "medium",
            },
            "Referrer-Policy": {
                "present": "Referrer-Policy" in headers,
                "recommendation": "Control referrer information leakage",
                "severity": "low",
            },
            "Permissions-Policy": {
                "present": "Permissions-Policy" in headers,
                "recommendation": "Restrict browser features and APIs",
                "severity": "low",
            },
            "X-XSS-Protection": {
                "present": "X-XSS-Protection" in headers,
                "recommendation": "Legacy header; use CSP instead",
                "severity": "low",
            },
        }

        results = []
        missing_count = 0
        for name, check in security_headers.items():
            if not check["present"]:
                missing_count += 1
                results.append({
                    "header": name,
                    "status": "MISSING",
                    "severity": check["severity"],
                    "recommendation": check["recommendation"],
                })

        return json.dumps({
            "url": url,
            "status_code": status_code,
            "total_headers": len(headers),
            "missing_security_headers": missing_count,
            "security_score": f"{7 - missing_count}/7",
            "details": results,
            "server": headers.get("Server", "Not disclosed"),
            "x_powered_by": headers.get("X-Powered-By", "Not disclosed"),
        }, ensure_ascii=False, indent=2)

    except Exception as e:
        return json.dumps({"error": str(e)})


def register_web_tools(registry):
    registry.register(
        name="url_analyzer",
        description="Analyze a URL for security concerns: suspicious patterns, brand spoofing, dangerous parameters, exposed paths, and IP-based URLs. Useful for phishing investigation and URL threat analysis.",
        parameters={
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to analyze"
                }
            },
            "required": ["url"]
        },
        func=_url_analyzer,
        category="web"
    )

    registry.register(
        name="headers_analyzer",
        description="Analyze HTTP response headers for security best practices. Checks for: HSTS, CSP, X-Frame-Options, X-Content-Type-Options, Referrer-Policy, and more. Returns a security score and missing header recommendations.",
        parameters={
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL to check security headers for"
                }
            },
            "required": ["url"]
        },
        func=_headers_analyzer,
        category="web"
    )
