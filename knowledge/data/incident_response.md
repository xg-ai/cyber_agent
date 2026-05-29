# Incident Response

Systematic approach to managing and investigating security incidents following the NIST and SANS frameworks.

## Incident Response Frameworks

### NIST SP 800-61 (Computer Security Incident Handling Guide)

The standard framework used by most organizations:

1. **Preparation**: Build capabilities before incidents occur
2. **Detection & Analysis**: Identify potential incidents
3. **Containment, Eradication & Recovery**: Stop incident, remove threat, restore
4. **Post-Incident Activity**: Lessons learned, improve for next time

### SANS PICERL
1. **P**reparation
2. **I**dentification
3. **C**ontainment
4. **E**radication
5. **R**ecovery
6. **L**essons Learned

---

## Phase 1: Preparation

### Build an Incident Response Team (CSIRT)
- **Roles**: Incident Commander, Technical Lead, Communications Lead, Legal/HR Liaison
- **Skills needed**: Forensics, malware analysis, network analysis, log analysis
- **On-call rotation**: 24/7 coverage for critical incidents

### Essential Tools
| Category | Tools |
|----------|-------|
| Forensics | EnCase, FTK, Volatility, Velociraptor, KAPE |
| Log Analysis | ELK Stack, Splunk, Graylog |
| Network Analysis | Wireshark, Zeek, Suricata, NetworkMiner |
| Memory Analysis | Volatility, Rekall, Mandiant Redline |
| Disk Imaging | dd, FTK Imager, Guymager |
| Threat Intel | MISP, VirusTotal, AlienVault OTX |
| Case Management | TheHive, GRR Rapid Response |

### Communication Plan
- Internal escalation path (who to call for what)
- External contacts (law enforcement, IR consultant retainer)
- Template communications (breach notification drafts)
- Secure communication channels (Signal, out-of-band)

### Asset Inventory
- Critical systems and data classification
- Network diagrams (up to date!)
- Gold images / known-good baselines
- Administrative credentials escrow (break-glass accounts)

---

## Phase 2: Detection & Analysis

### Sources of Detection
- **SIEM alerts**: Correlated events from multiple sources
- **EDR/XDR**: Endpoint behavioral detections
- **IDS/IPS**: Network-based attack signatures
- **User reports**: Phishing, suspicious activity
- **Threat intelligence**: IOCs matching internal logs
- **External notification**: Law enforcement, third parties, bug bounty

### Incident Severity Classification

| Severity | Definition | Response Time |
|----------|------------|---------------|
| Critical | Active data exfiltration, ransomware, domain admin compromise | Immediate (minutes) |
| High | Suspected compromise, malware on critical system | < 1 hour |
| Medium | Policy violation, isolated malware detection | < 4 hours |
| Low | Reconnaissance activity, minor policy issue | < 24 hours |

### Evidence Collection Order (Volatility)
Collect from most volatile to least volatile:
1. Memory (RAM dump)
2. Network state (connections, ARP cache, routing table)
3. Running processes
4. System information (logged on users, services)
5. File system / Registry
6. Disk image (bit-for-bit copy)

### Chain of Custody
- Document who collected evidence, when, and from where
- Record all transfers of evidence
- Use write-blockers for disk acquisition
- Hash evidence (SHA-256) to prove integrity
- Store original evidence securely, work on copies

---

## Phase 3: Containment

### Short-term Containment
- Isolate affected systems from network (disable NIC, not power off)
- Block known-bad IPs/domains at firewall/proxy
- Disable compromised accounts / force password reset
- Preserve volatile evidence BEFORE containment actions

### Long-term Containment
- Apply temporary fixes while planning eradication
- Segment network to prevent lateral movement
- Enhanced monitoring on contained systems
- Forensic image before wiping

### Containment Strategies
- **Isolate**: Remove from network, maintain power for memory forensics
- **Segregate**: Move to quarantine VLAN with restricted access
- **Monitor closely**: For low-criticality or when need to observe attacker activity

---

## Phase 4: Eradication

### Remove the Threat
- Re-image affected systems from known-good source
- Remove malware using verified tools
- Delete attacker persistence mechanisms
- Patch the vulnerability that was exploited
- Reset ALL credentials (assume they're compromised)

### Verify Eradication
- Scan with multiple AV/EDR tools
- Check for backdoors and webshells
- Review scheduled tasks and services
- Validate all persistence mechanisms are removed
- Penetration test the fix

---

## Phase 5: Recovery

### Restore Operations
- Bring systems back online in phased approach
- Restore data from clean backups (verify backup integrity first!)
- Enhanced monitoring during recovery period
- Gradual user access restoration
- Performance and functionality validation

### Recovery Validation
- System integrity checks
- Application functionality testing
- Security control verification
- Extended monitoring (2-4 weeks minimum)

---

## Phase 6: Lessons Learned

### Post-Incident Review
Hold a blameless post-mortem within 1 week. Document:
1. **Timeline**: What happened, when, and how was it discovered
2. **Root cause**: How did the attacker get in? What failed?
3. **Detection gap**: How long was the attacker present before detection (dwell time)?
4. **Response effectiveness**: What worked well? What didn't?
5. **Improvement plan**: Specific actions to prevent recurrence

### Metrics to Track
- MTTD (Mean Time to Detect)
- MTTR (Mean Time to Respond/Recover)
- Dwell time (time from initial compromise to detection)
- Containment time
- Full recovery time

---

## Critical Incident Types & Playbooks

### Ransomware Incident Playbook
1. Isolate affected systems immediately (network disconnect)
2. Identify ransomware strain (ID Ransomware, No More Ransom)
3. Preserve ransom note and encrypted files for analysis
4. Check for decryptor availability
5. Determine scope (which systems/shares affected)
6. DO NOT pay ransom (FBI/CISA guidance)
7. Restore from offline backups
8. Report to law enforcement

### Data Breach Playbook
1. Stop the data exfiltration (block IPs/accounts)
2. Determine what data was accessed/exfiltrated
3. Legal assessment (breach notification requirements)
4. Notify affected parties per regulations (GDPR: 72 hours)
5. Public relations response
6. Credit monitoring services for affected individuals

### Insider Threat Playbook
1. Disable access immediately
2. Preserve all logs (VPN, file access, email)
3. Forensic analysis of their systems
4. Interview (with HR/Legal present)
5. Audit recent activities for data exfiltration
6. Review and potentially revoke all shared credentials

## Regulatory Compliance
- **GDPR**: 72-hour breach notification to supervisory authority
- **HIPAA**: 60-day breach notification to affected individuals
- **PCI DSS**: Immediate containment + forensic investigation required
- **SEC**: Material incidents must be disclosed within 4 business days (2023 rules)
- **China CSL/MLPS 2.0**: Incident reporting and graded protection requirements

## Incident Response Checklist
- [ ] Incident declared and severity assigned
- [ ] Incident commander designated
- [ ] Secure communications established
- [ ] Evidence collection started (order of volatility)
- [ ] Chain of custody documented
- [ ] Containment actions taken
- [ ] Threat actor activity mapped (MITRE ATT&CK)
- [ ] IOCs shared with threat intel community
- [ ] Eradication verified
- [ ] Systems restored and monitored
- [ ] Post-incident review completed
- [ ] Lessons learned implemented
