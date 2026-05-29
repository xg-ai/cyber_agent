# ShadowMind - Cybersecurity AI Agent

An intelligent cybersecurity assistant powered by DeepSeek V4, featuring a Think-Execute agent loop, 13 built-in security tools, and a 7-domain knowledge base covering OWASP, web security, network security, cryptography, malware analysis, incident response, and penetration testing.

## Features

- **Agentic Think-Execute Loop** — The agent autonomously plans, invokes tools, and synthesizes results
- **13 Cybersecurity Tools** — WHOIS, DNS, SSL cert check, hash generation, encode/decode, password strength, URL/header analysis, IP geolocation, CVE lookup, port scanner, knowledge search
- **7 Knowledge Bases** — OWASP Top 10, Web Security, Network Security, Cryptography, Malware Analysis, Incident Response, Penetration Testing
- **Real-time SSE Streaming** — Server-Sent Events for live agent thoughts, tool execution, and responses
- **Conversation Memory** — Sliding window memory with DeepSeek V4 reasoning chain support
- **Dark Theme UI** — Cybersecurity-themed dark interface
- **Zero Database** — Local JSON file storage, no PostgreSQL or DB setup needed
- **DeepSeek V4 Native** — Supports `reasoning_effort` and `thinking` mode

## Architecture

```
User → UI (vanilla JS) → SSE ← FastAPI → Agent Core (Think-Execute Loop)
                              ↓
                         Tools (13 tools) + Knowledge Base (7 domains)
                              ↓
                         DeepSeek V4 API
```

### Inspired by JChatMind

This project mirrors the architecture of [JChatMind](https://github.com/Ninedea/jchatmind) (Spring Boot + Spring AI), reimplemented in Python with FastAPI for easier setup:

| Concept | JChatMind | ShadowMind |
|---------|-----------|------------|
| Framework | Spring Boot 3 | FastAPI |
| AI SDK | Spring AI | OpenAI Python SDK |
| Database | PostgreSQL + pgvector | Local JSON files |
| Frontend | React + Ant Design | Vanilla HTML/CSS/JS |
| Agent Pattern | Think-Execute Loop | Think-Execute Loop |
| Real-time | SSE | SSE |
| Async | Spring @Async | asyncio.create_task |

## Quick Start

### Prerequisites

- Python 3.9+
- DeepSeek API key ([get one here](https://platform.deepseek.com))

### 1. Clone & Configure

```bash
git clone https://github.com/YOUR_USERNAME/shadowmind.git
cd shadowmind

# Copy and edit config
cp config.example.yaml config.yaml
# Edit config.yaml → fill in your api_key
```

### 2. Install & Run

```bash
pip install -r requirements.txt
python main.py
```

Open **http://localhost:8000** in your browser.

> **Windows users**: If you have a system proxy set, add `--proxy ""` to the pip install command.

### 3. Start Chatting

1. A default agent is auto-created on first load
2. Click the preset cards or type your cybersecurity question
3. Watch the agent think, execute tools, and respond in real-time

## Project Structure

```
shadowmind/
├── main.py                    # FastAPI entry point
├── config.example.yaml        # Config template
├── requirements.txt           # Python dependencies
├── agent/
│   ├── core.py                # Think-Execute agent loop
│   ├── memory.py              # Conversation memory (sliding window)
│   ├── prompts.py             # System prompts
│   └── tools_registry.py      # Tool registration & dispatch
├── tools/
│   ├── network.py             # WHOIS, DNS, SSL cert check
│   ├── crypto.py              # Hash, encode/decode, password strength
│   ├── web.py                 # URL analyzer, HTTP headers
│   └── threat_intel.py        # IP geolocation, CVE lookup, port scanner
├── knowledge/
│   ├── manager.py             # Knowledge base loader & searcher
│   └── data/                  # 7 markdown knowledge files
├── storage/
│   └── local_store.py         # JSON file-based storage
├── api/
│   └── routes.py              # REST API + SSE endpoints
└── ui/
    ├── index.html             # Main chat interface
    ├── css/style.css          # Dark cybersecurity theme
    └── js/app.js              # Full frontend logic
```

## Available Tools

| Category | Tool | Description |
|----------|------|-------------|
| Network | `whois_lookup` | Domain WHOIS registration info |
| Network | `dns_lookup` | DNS record query (A/MX/NS/TXT...) |
| Network | `ssl_cert_check` | SSL/TLS certificate validation |
| Crypto | `hash_generate` | MD5/SHA1/SHA256/SHA512 hash |
| Crypto | `encode_decode` | Base64/Hex/URL encode & decode |
| Crypto | `password_strength` | Password strength analysis |
| Web | `url_analyzer` | URL security analysis & phishing detection |
| Web | `headers_analyzer` | HTTP security headers audit |
| Threat Intel | `ip_geolocation` | IP geolocation & threat info |
| Threat Intel | `cve_lookup` | CVE vulnerability lookup |
| Threat Intel | `port_scanner` | Basic TCP port scan |
| Knowledge | `knowledge_search` | Search cybersecurity knowledge base |
| System | `terminate` | End conversation with final answer |

## Knowledge Base Domains

- **OWASP Top 10 (2021)** — All 10 categories with examples and prevention
- **Web Security** — XSS, CSRF, SQL injection, file upload, JWT, CORS
- **Network Security** — Firewalls, IDS/IPS, DDoS, ARP, DNS attacks, VPN
- **Cryptography** — AES, RSA, ECC, TLS 1.3, password hashing, post-quantum
- **Malware Analysis** — Static/dynamic analysis, ATT&CK framework, IoCs
- **Incident Response** — NIST/SANS frameworks, playbooks, compliance
- **Penetration Testing** — PTES methodology, tools, CVSS scoring, reporting

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/agents` | List all agents |
| POST | `/api/agents` | Create agent |
| PUT | `/api/agents/{id}` | Update agent |
| DELETE | `/api/agents/{id}` | Delete agent |
| GET | `/api/sessions` | List chat sessions |
| POST | `/api/sessions` | Create session |
| DELETE | `/api/sessions/{id}` | Delete session |
| GET | `/api/sessions/{id}/messages` | Get messages |
| GET | `/api/chat/connect/{id}` | SSE event stream |
| POST | `/api/chat/send` | Send message & run agent |
| GET | `/api/knowledge-bases` | List knowledge bases |
| GET | `/api/knowledge-bases/{id}` | Get KB content |
| GET | `/api/tools` | List available tools |
| GET | `/api/config` | View config (API key masked) |

## License

MIT License

## Disclaimer

This tool is for **educational and defensive security purposes only**. Do not use it to attack systems without authorization. The authors assume no liability for misuse.
