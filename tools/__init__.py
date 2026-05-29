"""Cybersecurity tools for the agent."""
from .network import register_network_tools
from .crypto import register_crypto_tools
from .web import register_web_tools
from .threat_intel import register_threat_intel_tools
from agent.tools_registry import tool_registry
from agent.memory import ConversationMemory


def register_all_tools():
    """Register all cybersecurity tools with the global registry."""
    register_network_tools(tool_registry)
    register_crypto_tools(tool_registry)
    register_web_tools(tool_registry)
    register_threat_intel_tools(tool_registry)
    # Register the terminate tool (always available)
    tool_registry.register(
        name="terminate",
        description="End the conversation and provide your final answer to the user. Call this when you have fully answered the user's question.",
        parameters={
            "type": "object",
            "properties": {
                "answer": {
                    "type": "string",
                    "description": "Your final comprehensive answer to the user's question"
                }
            },
            "required": ["answer"]
        },
        func=lambda answer: answer,
        category="system"
    )
    # Register knowledge base query tool
    tool_registry.register(
        name="knowledge_search",
        description="Search the cybersecurity knowledge base for information about a specific topic. Use this to get accurate security knowledge about OWASP, network security, cryptography, malware analysis, incident response, penetration testing, and web security.",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The security topic or concept to search for (e.g., 'XSS prevention', 'RSA encryption', 'OWASP Top 10')"
                },
                "domain": {
                    "type": "string",
                    "enum": ["owasp", "web_security", "network_security", "cryptography", "malware_analysis", "incident_response", "pentesting"],
                    "description": "Optional: specific knowledge domain to search within"
                }
            },
            "required": ["query"]
        },
        func=lambda query, domain=None: _knowledge_search(query, domain),
        category="knowledge"
    )


def _knowledge_search(query: str, domain: str = None) -> str:
    """Search the local knowledge base files."""
    import os
    from pathlib import Path

    kb_dir = Path(__file__).parent.parent / "knowledge" / "data"
    results = []

    domains = [domain] if domain else [
        "owasp_top10", "web_security", "network_security",
        "cryptography", "malware_analysis", "incident_response", "pentesting"
    ]

    query_lower = query.lower()
    query_terms = query_lower.split()

    for d in domains:
        file_path = kb_dir / f"{d}.md"
        if not file_path.exists():
            continue

        content = file_path.read_text(encoding="utf-8")
        lines = content.split("\n")
        matched_lines = []
        current_section = ""

        for i, line in enumerate(lines):
            if line.startswith("## "):
                current_section = line.replace("## ", "").strip()

            if any(term in line.lower() for term in query_terms):
                context_start = max(0, i - 1)
                context_end = min(len(lines), i + 3)
                context = "\n".join(lines[context_start:context_end])
                matched_lines.append({
                    "section": current_section,
                    "line_number": i + 1,
                    "context": context
                })

        if matched_lines:
            title = lines[0].replace("# ", "") if lines else d
            results.append(f"## {title}")
            for m in matched_lines[:5]:  # Limit results per domain
                results.append(f"### {m['section']} (line {m['line_number']})\n{m['context']}\n")

    if not results:
        return f"No results found for '{query}' in the knowledge base. Try different keywords or a broader domain."

    return "\n".join(results[:10])  # Limit total results
