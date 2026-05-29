"""Threat intelligence tools: CVE lookup, IP geolocation, port scanner."""

import json
import socket
import concurrent.futures
import re


def _ip_geolocation(ip: str) -> str:
    """Look up IP address geolocation using free API."""
    try:
        import urllib.request
        url = f"http://ip-api.com/json/{ip}?fields=status,message,country,regionName,city,lat,lon,isp,org,as,proxy,hosting"
        req = urllib.request.Request(url, headers={"User-Agent": "ShadowMind/1.0"})
        response = urllib.request.urlopen(req, timeout=10)
        data = json.loads(response.read().decode("utf-8"))

        if data.get("status") != "success":
            return json.dumps({"error": data.get("message", "Lookup failed")})

        return json.dumps({
            "ip": ip,
            "country": data.get("country"),
            "region": data.get("regionName"),
            "city": data.get("city"),
            "latitude": data.get("lat"),
            "longitude": data.get("lon"),
            "isp": data.get("isp"),
            "organization": data.get("org"),
            "as_number": data.get("as"),
            "is_proxy": data.get("proxy", False),
            "is_hosting": data.get("hosting", False),
        }, ensure_ascii=False, indent=2)
    except Exception as e:
        return json.dumps({"error": f"IP geolocation failed: {str(e)}"})


def _cve_lookup(cve_id: str) -> str:
    """Look up CVE information from NVD or known CVEs database."""
    # Common CVEs knowledge base
    known_cves = {
        "CVE-2017-0144": {
            "description": "EternalBlue - SMBv1 remote code execution vulnerability",
            "severity": "CRITICAL (9.8)",
            "affected": "Microsoft Windows (XP to Server 2012)",
            "type": "Remote Code Execution",
            "exploit": "Used by WannaCry and NotPetya ransomware",
            "mitigation": "Apply MS17-010 patch, disable SMBv1",
        },
        "CVE-2014-0160": {
            "description": "Heartbleed - OpenSSL information disclosure vulnerability",
            "severity": "HIGH (7.5)",
            "affected": "OpenSSL 1.0.1 to 1.0.1f",
            "type": "Information Disclosure",
            "exploit": "Leaks server memory contents including private keys",
            "mitigation": "Upgrade OpenSSL to 1.0.1g or later",
        },
        "CVE-2021-44228": {
            "description": "Log4Shell - Apache Log4j2 JNDI injection vulnerability",
            "severity": "CRITICAL (10.0)",
            "affected": "Apache Log4j2 2.0 to 2.14.1",
            "type": "Remote Code Execution",
            "exploit": "JNDI lookup can load remote code via LDAP/RMI",
            "mitigation": "Upgrade to Log4j2 2.17.0+ or apply vendor patches",
        },
        "CVE-2021-34527": {
            "description": "PrintNightmare - Windows Print Spooler RCE",
            "severity": "CRITICAL (8.8)",
            "affected": "Microsoft Windows",
            "type": "Remote Code Execution",
            "exploit": "RCE via RpcAddPrinterDriverEx()",
            "mitigation": "Apply Microsoft security update, disable Print Spooler if unused",
        },
        "CVE-2020-1472": {
            "description": "ZeroLogon - Netlogon Elevation of Privilege",
            "severity": "CRITICAL (10.0)",
            "affected": "Microsoft Windows Server (2008 R2 to 2019)",
            "type": "Privilege Escalation",
            "exploit": "Attacker can impersonate any domain controller",
            "mitigation": "Apply August 2020 security update",
        },
        "CVE-2022-22965": {
            "description": "Spring4Shell - Spring Framework RCE",
            "severity": "CRITICAL (9.8)",
            "affected": "Spring Framework 5.3.0 to 5.3.17, 5.2.0 to 5.2.19",
            "type": "Remote Code Execution",
            "exploit": "Data binding leads to remote code execution via Tomcat",
            "mitigation": "Upgrade to Spring Framework 5.3.18+ or 5.2.20+",
        },
        "CVE-2023-23397": {
            "description": "Microsoft Outlook Privilege Escalation",
            "severity": "CRITICAL (9.8)",
            "affected": "Microsoft Outlook 2013/2016/2019/365",
            "type": "Privilege Escalation",
            "exploit": "NTLM hash leak via calendar invite sound file path",
            "mitigation": "Apply March 2023 security update",
        },
        "CVE-2021-26855": {
            "description": "ProxyLogon - Exchange Server SSRF",
            "severity": "CRITICAL (9.8)",
            "affected": "Microsoft Exchange Server 2013/2016/2019",
            "type": "Server-Side Request Forgery",
            "exploit": "Unauthenticated SSRF leads to RCE via Exchange",
            "mitigation": "Apply March 2021 Exchange security updates",
        },
    }

    cve_id = cve_id.upper().strip()
    if not re.match(r"^CVE-\d{4}-\d{4,}$", cve_id):
        return json.dumps({"error": f"Invalid CVE format. Expected format: CVE-YYYY-NNNN"})

    if cve_id in known_cves:
        return json.dumps({"cve_id": cve_id, **known_cves[cve_id]}, ensure_ascii=False, indent=2)
    else:
        return json.dumps({
            "cve_id": cve_id,
            "message": "CVE not found in local database. For full details, check:",
            "nvd_url": f"https://nvd.nist.gov/vuln/detail/{cve_id}",
            "mitre_url": f"https://cve.mitre.org/cgi-bin/cvename.cgi?name={cve_id}",
            "tip": "The local database covers major/historic CVEs. Use the URLs above for the latest CVE information."
        }, ensure_ascii=False, indent=2)


def _port_scanner(host: str, ports: str = "21,22,23,25,53,80,110,143,443,445,993,995,3306,3389,5432,8080,8443,9090") -> str:
    """Scan common ports on a host to check which are open (basic TCP connect scan)."""
    port_list = []
    for p in ports.split(","):
        p = p.strip()
        if "-" in p:
            start, end = p.split("-", 1)
            port_list.extend(range(int(start), int(end) + 1))
        else:
            port_list.append(int(p))

    # Limit number of ports to avoid abuse
    if len(port_list) > 50:
        port_list = port_list[:50]

    common_services = {
        21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
        53: "DNS", 80: "HTTP", 110: "POP3", 143: "IMAP",
        443: "HTTPS", 445: "SMB", 993: "IMAPS", 995: "POP3S",
        3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL",
        6379: "Redis", 8080: "HTTP-Alt", 8443: "HTTPS-Alt",
        9090: "Web-Console", 27017: "MongoDB", 9200: "Elasticsearch",
    }

    open_ports = []
    closed_ports = []

    def check_port(port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2)
            result = sock.connect_ex((host, port))
            sock.close()
            service = common_services.get(port, "Unknown")
            if result == 0:
                return ("open", port, service)
            else:
                return ("closed", port, service)
        except socket.gaierror:
            return ("error", port, "Host resolution failed")
        except Exception as e:
            return ("error", port, str(e))

    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        futures = [executor.submit(check_port, port) for port in port_list]
        for future in concurrent.futures.as_completed(futures):
            status, port, service = future.result()
            if status == "open":
                open_ports.append({"port": port, "service": service})
            elif status == "closed":
                closed_ports.append({"port": port, "service": service})

    return json.dumps({
        "host": host,
        "scanned_ports": len(port_list),
        "open_ports": sorted(open_ports, key=lambda x: x["port"]),
        "open_count": len(open_ports),
        "risk_assessment": (
            "HIGH - Multiple sensitive services exposed" if len(open_ports) > 5
            else "MEDIUM - Some services exposed" if len(open_ports) > 2
            else "LOW - Minimal exposure"
        ),
        "note": "This is a basic TCP connect scan for educational purposes only. Only scan hosts you own or have explicit permission to test."
    }, ensure_ascii=False, indent=2)


def register_threat_intel_tools(registry):
    registry.register(
        name="ip_geolocation",
        description="Look up IP address geolocation information: country, city, ISP, organization, and whether it's a proxy or hosting IP. Useful for threat intelligence and attack attribution.",
        parameters={
            "type": "object",
            "properties": {
                "ip": {
                    "type": "string",
                    "description": "The IP address to look up (IPv4 or IPv6)"
                }
            },
            "required": ["ip"]
        },
        func=_ip_geolocation,
        category="threat_intel"
    )

    registry.register(
        name="cve_lookup",
        description="Look up CVE (Common Vulnerabilities and Exposures) information. The local database covers major CVEs including EternalBlue, Heartbleed, Log4Shell, PrintNightmare, ZeroLogon, Spring4Shell, ProxyLogon, and more.",
        parameters={
            "type": "object",
            "properties": {
                "cve_id": {
                    "type": "string",
                    "description": "CVE ID to look up (e.g., 'CVE-2021-44228' for Log4Shell)"
                }
            },
            "required": ["cve_id"]
        },
        func=_cve_lookup,
        category="threat_intel"
    )

    registry.register(
        name="port_scanner",
        description="Perform a basic TCP port scan to identify open ports and services on a host. This is for educational/authorized testing only. Do NOT scan hosts without permission.",
        parameters={
            "type": "object",
            "properties": {
                "host": {
                    "type": "string",
                    "description": "Hostname or IP address to scan (only scan systems you own or have permission to test)"
                },
                "ports": {
                    "type": "string",
                    "description": "Comma-separated list of ports or ranges (e.g., '80,443,8080' or '1-1024'). Default scans common service ports."
                }
            },
            "required": ["host"]
        },
        func=_port_scanner,
        category="threat_intel"
    )
