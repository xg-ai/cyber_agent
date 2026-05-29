# Web Security

Comprehensive guide to web application security vulnerabilities, defenses, and best practices.

## Cross-Site Scripting (XSS)

XSS allows attackers to inject client-side scripts into web pages viewed by other users.

### Types of XSS
- **Stored XSS**: Malicious script is permanently stored on the target server (database, forum, comment). Most dangerous type.
- **Reflected XSS**: Script is reflected off the web server in an error message, search result, or HTTP response. Delivered via phishing links.
- **DOM-based XSS**: Vulnerability exists in client-side JavaScript code. The server response is unchanged.

### Prevention
- Output encode all user-supplied data for the correct context (HTML, JavaScript, CSS, URL)
- Use Content-Security-Policy (CSP) headers: `Content-Security-Policy: default-src 'self'`
- Use httpOnly cookies to prevent cookie theft via JavaScript
- Validate input on both client and server side
- Use modern frameworks that auto-escape (React's JSX, Vue templates)

## Cross-Site Request Forgery (CSRF)

CSRF forces authenticated users to submit unwanted requests to a web application they're currently authenticated to.

### Prevention
- **CSRF tokens**: Unique, unpredictable token per session/request
- **SameSite cookies**: `Set-Cookie: session=...; SameSite=Lax`
- **Custom headers**: Require custom headers (X-Requested-With) for state changes
- **Re-authentication**: Require password for sensitive operations
- **Double-submit cookie pattern**: Cookie value + request parameter must match

## SQL Injection Deep Dive

### Classic examples
```sql
-- Authentication bypass
SELECT * FROM users WHERE username = 'admin'--' AND password = 'anything'

-- UNION-based extraction
' UNION SELECT username, password FROM users--

-- Blind SQLi (boolean-based)
' AND SUBSTRING((SELECT password FROM users LIMIT 1), 1, 1) = 'a'--

-- Time-based blind
' AND IF(SUBSTRING(version(),1,1)='5', SLEEP(5), 0)--
```

### Defense in Depth
1. Prepared statements (primary defense)
2. Stored procedures (if properly implemented)
3. Input validation (allowlist characters)
4. Least privilege database accounts
5. Web Application Firewall (WAF)

## File Upload Vulnerabilities

### Attack vectors
- Upload executable files (.php, .jsp, .asp) disguised as images
- Path traversal in filename: `../../../var/www/html/shell.php`
- Double extension: `image.jpg.php`
- Null byte injection (legacy): `shell.php%00.jpg`

### Prevention
- Validate file type by content (magic bytes), not just extension
- Store uploaded files outside webroot
- Rename files on upload (UUID-based names)
- Limit file size
- Scan uploaded files for malware
- Serve files via a handler script, never directly

## Authentication and Session Security

### Session Fixation
Attacker tricks user into using a known session ID. After login, attacker hijacks the authenticated session.

**Fix**: Regenerate session ID after login.

### JWT Security
- Never accept `alg: none`
- Use strong signing keys (RS256: 2048+ bits, HS256: 256+ bits)
- Set short expiration times
- Don't store sensitive data in JWT payload (it's base64, not encrypted)
- Validate all claims (iss, aud, exp, nbf)

## CORS (Cross-Origin Resource Sharing)

### Common Misconfigurations
- `Access-Control-Allow-Origin: *` (allows any origin)
- Reflecting the Origin header blindly
- `Access-Control-Allow-Credentials: true` with wildcard origin
- Exposing sensitive endpoints via CORS

### Secure CORS Configuration
```
Access-Control-Allow-Origin: https://trusted-app.com
Access-Control-Allow-Methods: GET, POST
Access-Control-Allow-Headers: Content-Type
```

## Web Security Checklist

1. All traffic over HTTPS (TLS 1.2+)
2. Security headers configured (HSTS, CSP, X-Frame-Options, X-Content-Type-Options)
3. All user input validated and encoded
4. Prepared statements for all database queries
5. CSRF protection on all state-changing requests
6. Strong password policy + MFA available
7. Rate limiting on authentication endpoints
8. Session management: httpOnly, Secure, SameSite cookies
9. No sensitive data in URLs or client-side storage
10. Regular dependency vulnerability scanning
11. WAF in front of production applications
12. Proper error handling (no stack traces to users)
