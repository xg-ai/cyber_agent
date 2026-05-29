# Network Security

Fundamentals of network security, including protocols, firewalls, IDS/IPS, and defense strategies.

## OSI Model & Security Implications

| Layer | Name | Security Controls |
|-------|------|-------------------|
| 7 | Application | WAF, API security, input validation |
| 6 | Presentation | TLS/SSL encryption, encoding validation |
| 5 | Session | Authentication, session management |
| 4 | Transport | Firewall (stateful), TCP/UDP filtering |
| 3 | Network | IPSec, packet filtering, network segmentation |
| 2 | Data Link | VLAN segmentation, 802.1X port security |
| 1 | Physical | Physical access control, cable locks |

## Firewalls

### Types
- **Packet Filtering**: Inspects packet headers (IP, port). Fast but limited.
- **Stateful Inspection**: Maintains connection state table. Most common type.
- **Application Gateway (Proxy)**: Inspects application-layer data. Most secure, slowest.
- **Next-Gen Firewall (NGFW)**: Combines stateful + DPI + application awareness + IPS.

### Firewall Rules Best Practice
1. Default deny (whitelist approach)
2. Least privilege access
3. Explicit deny + logging for suspicious traffic
4. Regular rule reviews (quarterly)
5. Egress filtering (not just ingress)

## Intrusion Detection/Prevention Systems (IDS/IPS)

### IDS vs IPS
- **IDS (Detection)**: Passive monitoring, alerts on suspicious activity. Out-of-band.
- **IPS (Prevention)**: Inline device, can block traffic automatically.

### Detection Methods
- **Signature-based**: Pattern matching against known attacks. Low false positive, can't detect zero-day.
- **Anomaly-based**: Baseline normal behavior, alert on deviations. Can detect zero-day, higher false positives.
- **Heuristic/Behavioral**: Rules based on known attack behaviors and TTPs.

### Placement
- Network-based (NIDS): Monitor entire network segment
- Host-based (HIDS): Monitor individual host activity

## Common Network Attacks

### 1. DDoS (Distributed Denial of Service)
- **Volumetric**: Flood bandwidth (UDP flood, ICMP flood, DNS amplification)
- **Protocol**: Exploit protocol weaknesses (SYN flood, Smurf attack)
- **Application Layer**: HTTP flood, Slowloris, targeting app resources

**Mitigation**: Rate limiting, CDN/DDoS scrubbing services, anycast distribution, SYN cookies

### 2. ARP Spoofing/Poisoning
Attacker sends falsified ARP messages to associate their MAC with another host's IP, enabling MITM.

**Mitigation**: Static ARP entries, DHCP snooping, dynamic ARP inspection (DAI)

### 3. DNS Attacks
- **DNS Cache Poisoning**: Injecting false DNS records into resolver cache
- **DNS Tunneling**: Using DNS queries/responses to exfiltrate data
- **DNSSEC**: Adds cryptographic signatures to DNS records for authenticity

### 4. Man-in-the-Middle (MITM)
Attacker intercepts and potentially alters communication between two parties.

**Defense**: TLS/SSL with certificate pinning, mutual TLS (mTLS), VPN

## Network Security Architecture

### Defense in Depth
```
Internet → Border Router → Firewall → IPS → Internal Router → Switch → Host Firewall → Application
```

### Network Segmentation
- **VLANs**: Logical separation on same physical infrastructure
- **DMZ**: Network segment for public-facing services
- **Zero Trust**: No implicit trust based on network location
- **Microsegmentation**: Fine-grained isolation at workload level

### VPN Technologies
- **IPSec**: Network layer, site-to-site or remote access
- **SSL/TLS VPN**: Application layer (HTTPS-based), clientless option
- **WireGuard**: Modern, simpler, high-performance VPN protocol
- **Split Tunneling**: Only route specific traffic through VPN

## Network Monitoring Tools

- **Wireshark/tcpdump**: Packet capture and analysis
- **nmap**: Network discovery and port scanning
- **Zeek (formerly Bro)**: Network security monitoring
- **Snort/Suricata**: Open-source IDS/IPS
- **NetFlow/sFlow**: Network traffic flow data collection

## Best Practices

1. Implement network segmentation (DMZ, internal, management)
2. Use stateful firewalls with default-deny rules
3. Deploy IDS/IPS at network entry/exit points
4. Monitor and analyze network traffic (NetFlow, packet capture)
5. Keep all network devices patched and hardened
6. Use strong authentication for network device access (TACACS+/RADIUS)
7. Disable unused services and ports on all network devices
8. Implement 802.1X for wired and wireless network access
9. Encrypt sensitive traffic in transit (TLS 1.2+, IPSec)
10. Maintain network diagrams and asset inventory
