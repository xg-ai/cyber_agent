"""Knowledge base manager for loading and searching markdown knowledge files."""

from pathlib import Path
from typing import Optional


class KnowledgeManager:
    """Manages cybersecurity knowledge base markdown files."""

    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = Path(__file__).parent / "data"
        self.data_dir = Path(data_dir)
        self._cache: dict[str, str] = {}

    def list_knowledge_bases(self) -> list[dict]:
        """List all available knowledge base files."""
        kbs = []
        for f in sorted(self.data_dir.glob("*.md")):
            content = f.read_text(encoding="utf-8")
            # Extract title from first line
            title = f.stem.replace("_", " ").title()
            first_line = content.split("\n")[0]
            if first_line.startswith("# "):
                title = first_line.replace("# ", "")
            kbs.append({
                "id": f.stem,
                "name": title,
                "file": f.name,
                "size": len(content),
                "size_kb": round(len(content) / 1024, 1),
            })
        return kbs

    def get_content(self, kb_id: str) -> Optional[str]:
        """Get full content of a knowledge base file."""
        if kb_id in self._cache:
            return self._cache[kb_id]

        file_path = self.data_dir / f"{kb_id}.md"
        if not file_path.exists():
            return None

        content = file_path.read_text(encoding="utf-8")
        self._cache[kb_id] = content
        return content

    def search(self, query: str, domain: Optional[str] = None) -> str:
        """Search knowledge bases for relevant content."""
        domains = [domain] if domain else [f.stem for f in self.data_dir.glob("*.md")]
        results = []
        query_terms = query.lower().split()

        for domain_id in domains:
            content = self.get_content(domain_id)
            if not content:
                continue

            lines = content.split("\n")
            matched_sections = []
            current_section = ""
            current_lines = []

            for i, line in enumerate(lines):
                if line.startswith("## "):
                    # Save previous section if it had matches
                    if current_lines:
                        matched_sections.append({
                            "section": current_section,
                            "content": "\n".join(current_lines)
                        })
                    current_section = line.replace("## ", "").strip()
                    current_lines = []

                if any(term in line.lower() for term in query_terms):
                    context_start = max(0, i - 1)
                    context_end = min(len(lines), i + 4)
                    current_lines.append("\n".join(lines[context_start:context_end]))

            # Don't forget the last section
            if current_lines:
                matched_sections.append({
                    "section": current_section,
                    "content": "\n".join(current_lines)
                })

            if matched_sections:
                title = lines[0].replace("# ", "") if lines else domain_id
                results.append(f"## {title}")
                for m in matched_sections[:3]:
                    results.append(f"### {m['section']}\n{m['content']}\n")

        if not results:
            return f"No matching content found for '{query}'."

        return "\n".join(results[:8])

    def get_summary(self, kb_id: str) -> Optional[str]:
        """Get a summary (first 500 characters) of a knowledge base."""
        content = self.get_content(kb_id)
        if not content:
            return None
        # Skip the title line, get first substantive content
        lines = content.split("\n")
        summary_lines = []
        for line in lines[1:]:
            if line.strip() and not line.startswith("#"):
                summary_lines.append(line.strip())
            if len("\n".join(summary_lines)) > 500:
                break
        return "\n".join(summary_lines)


# Global instance
knowledge_manager = KnowledgeManager()
