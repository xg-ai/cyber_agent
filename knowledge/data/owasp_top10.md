# OWASP Top 10 (2021)

The OWASP Top 10 is a standard awareness document for developers and web application security. It represents a broad consensus about the most critical security risks to web applications.

## A01: Broken Access Control

Access control enforces policy such that users cannot act outside of their intended permissions. Failures typically lead to unauthorized information disclosure, modification, or destruction of data.

**Common vulnerabilities:**
- Violation of the principle of least privilege
- Bypassing access control checks by modifying the URL
- Elevation of privilege by acting as an admin without logging in
- CORS misconfiguration allows unauthorized API access
- JWT tokens without proper validation

**Prevention:**
- Deny by default - implement access control at the application layer
- Use server-side checks only (client-side controls are cosmetic)
- Log access control failures and alert admins
- Rate limit API and controller access

## A02: Cryptographic Failures

Previously known as "Sensitive Data Exposure". Failures in cryptography lead to exposure of sensitive data.

**Common vulnerabilities:**
- Transmitting data in cleartext (HTTP, FTP, SMTP)
- Using weak or outdated cryptographic algorithms (MD5, SHA1, RC4)
- Hardcoded encryption keys in source code
- Not enforcing encryption (missing HSTS headers)
- Weak TLS configuration (accepting deprecated protocols)

**Prevention:**
- Classify data: sensitive vs non-sensitive
- Encrypt all sensitive data at rest and in transit
- Use up-to-date, strong standard algorithms (AES-256-GCM, SHA-256)
- Disable caching for sensitive responses
- Always use TLS 1.2+ with strong cipher suites

## A03: Injection

User-supplied data is interpreted as commands or queries by the application. SQL injection, XSS, command injection, LDAP injection are all forms.

**SQL Injection example:**
```sql
-- Input: ' OR '1'='1' --
SELECT * FROM users WHERE username = '' OR '1'='1' --' AND password = '...'
```

**Prevention:**
- Use parameterized queries / prepared statements (the #1 defense)
- Use ORM frameworks correctly (they can still be vulnerable)
- Escape special characters for the specific interpreter
- Apply input validation (allowlist, not denylist)
- Use LIMIT and other SQL controls within queries

## A04: Insecure Design

A broad category covering missing or ineffective security controls that stem from design flaws rather than implementation bugs.

**Examples:**
- Missing rate limiting on login endpoints
- Password reset that only requires email without verification
- No separation of tenant data in multi-tenant applications
- Exposing internal object references without authorization
- Business logic flaws (e.g., applying coupon multiple times)

**Prevention:**
- Threat modeling (STRIDE, PASTA) during design phase
- Security requirements definition in user stories
- Secure design patterns and reference architectures
- Regular security design reviews

## A05: Security Misconfiguration

Security settings are defined, implemented, and maintained with default or insecure values.

**Common issues:**
- Default accounts and passwords left enabled
- Unnecessary features enabled (ports, services, pages)
- Error messages revealing stack traces to users
- Cloud storage buckets with public access
- Directory listing enabled on web servers

**Prevention:**
- Repeatable hardening process - automated deployment with secure defaults
- Minimal platform - remove unused features, components, docs
- Segmentation - separate application components with proper network controls
- Security headers (CSP, HSTS, X-Frame-Options, etc.)

## A06: Vulnerable and Outdated Components

Using components (libraries, frameworks, modules) with known vulnerabilities.

**Prevention:**
- Maintain a software bill of materials (SBOM)
- Use dependency scanning tools (OWASP Dependency-Check, Snyk, npm audit)
- Subscribe to vulnerability databases (CVE, NVD, OSV)
- Only use components from trusted sources
- Have a patch management process for updating components

## A07: Identification and Authentication Failures

Weaknesses in authentication and session management.

**Issues:**
- Permits brute force / credential stuffing attacks
- Allows weak passwords (e.g., "password1")
- Uses plain text or weakly hashed passwords
- Missing multi-factor authentication (MFA)
- Session IDs exposed in URL or not rotated on login

**Prevention:**
- Implement MFA wherever possible
- Use strong password policies (NIST SP 800-63B)
- Rate limit login attempts, use account lockout
- Use secure session management (httpOnly, Secure, SameSite cookies)
- Never store passwords in plaintext (use bcrypt/scrypt/argon2)

## A08: Software and Data Integrity Failures

Code and infrastructure that does not protect against integrity violations.

**Examples:**
- Insecure CI/CD pipelines allowing unauthorized code
- Deserialization of untrusted data (Java, Python pickle)
- Auto-update mechanisms without signature verification
- SolarWinds-style supply chain attacks

**Prevention:**
- Use dependency verification (checksums, signatures)
- Use trusted repositories only
- Implement code signing for updates
- Avoid deserializing untrusted data

## A09: Security Logging and Monitoring Failures

Insufficient logging makes it impossible to detect, investigate, and respond to breaches.

**Prevention:**
- Log all login attempts, access control failures, and input validation failures
- Use structured logging formats (JSON)
- Implement log integrity controls (write-once storage, HMAC-signed logs)
- Set up real-time alerting for suspicious activities
- Retain logs per compliance requirements (PCI DSS: 1 year)

## A10: Server-Side Request Forgery (SSRF)

SSRF allows an attacker to induce the server to make requests to unintended locations.

**Prevention:**
- Network layer: Segment remote resource access
- Application layer: Validate/sanitize all user-supplied URLs
- Use allowlists for DNS names/IPs the application needs
- Disable HTTP redirects, or validate redirect targets
- Never send raw responses to the client
