"""Local JSON file storage - no database required."""
import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional


class LocalStore:
    """JSON file based storage for agents, sessions, and messages."""

    def __init__(self, base_path: str = "./storage/data"):
        self.base_path = Path(base_path)
        self.agents_file = self.base_path / "agents.json"
        self.sessions_file = self.base_path / "sessions.json"
        self._ensure_files()

    def _ensure_files(self):
        self.base_path.mkdir(parents=True, exist_ok=True)
        for f in [self.agents_file, self.sessions_file]:
            if not f.exists():
                f.write_text("[]", encoding="utf-8")

    def _read(self, file: Path) -> list:
        return json.loads(file.read_text(encoding="utf-8"))

    def _write(self, file: Path, data: list):
        file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # ---- Agents ----

    def list_agents(self) -> list:
        return self._read(self.agents_file)

    def get_agent(self, agent_id: str) -> Optional[dict]:
        for a in self._read(self.agents_file):
            if a["id"] == agent_id:
                return a
        return None

    def create_agent(self, data: dict) -> dict:
        agents = self._read(self.agents_file)
        agent = {
            "id": str(uuid.uuid4())[:8],
            "name": data.get("name", "Security Agent"),
            "model": data.get("model", "deepseek-chat"),
            "system_prompt": data.get("system_prompt", ""),
            "knowledge_bases": data.get("knowledge_bases", []),
            "tools": data.get("tools", []),
            "created_at": datetime.now().isoformat(),
        }
        agents.append(agent)
        self._write(self.agents_file, agents)
        return agent

    def update_agent(self, agent_id: str, data: dict) -> Optional[dict]:
        agents = self._read(self.agents_file)
        for i, a in enumerate(agents):
            if a["id"] == agent_id:
                for k in ["name", "model", "system_prompt", "knowledge_bases", "tools"]:
                    if k in data:
                        a[k] = data[k]
                agents[i] = a
                self._write(self.agents_file, agents)
                return a
        return None

    def delete_agent(self, agent_id: str) -> bool:
        agents = self._read(self.agents_file)
        agents = [a for a in agents if a["id"] != agent_id]
        self._write(self.agents_file, agents)
        # Also delete related sessions
        sessions = self._read(self.sessions_file)
        sessions = [s for s in sessions if s.get("agent_id") != agent_id]
        self._write(self.sessions_file, sessions)
        return True

    # ---- Sessions ----

    def list_sessions(self, agent_id: str = None) -> list:
        sessions = self._read(self.sessions_file)
        if agent_id:
            sessions = [s for s in sessions if s.get("agent_id") == agent_id]
        return sorted(sessions, key=lambda s: s.get("updated_at", ""), reverse=True)

    def get_session(self, session_id: str) -> Optional[dict]:
        for s in self._read(self.sessions_file):
            if s["id"] == session_id:
                return s
        return None

    def create_session(self, data: dict) -> dict:
        sessions = self._read(self.sessions_file)
        session = {
            "id": str(uuid.uuid4())[:8],
            "agent_id": data.get("agent_id", ""),
            "title": data.get("title", "New Chat"),
            "messages": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }
        sessions.append(session)
        self._write(self.sessions_file, sessions)
        return session

    def delete_session(self, session_id: str) -> bool:
        sessions = self._read(self.sessions_file)
        sessions = [s for s in sessions if s["id"] != session_id]
        self._write(self.sessions_file, sessions)
        return True

    def add_message(self, session_id: str, msg: dict) -> Optional[dict]:
        sessions = self._read(self.sessions_file)
        for i, s in enumerate(sessions):
            if s["id"] == session_id:
                message = {
                    "id": str(uuid.uuid4())[:8],
                    "role": msg["role"],
                    "content": msg.get("content", ""),
                    "tool_calls": msg.get("tool_calls"),
                    "tool_name": msg.get("tool_name"),
                    "timestamp": datetime.now().isoformat(),
                }
                s["messages"].append(message)
                s["updated_at"] = datetime.now().isoformat()
                if len(s["messages"]) == 2 and s["title"] == "New Chat":
                    # Auto-title from first user message
                    user_text = msg.get("content", "")[:40]
                    s["title"] = user_text + ("..." if len(msg.get("content", "")) > 40 else "")
                sessions[i] = s
                self._write(self.sessions_file, sessions)
                return message
        return None

    def get_messages(self, session_id: str, limit: int = 40) -> list:
        session = self.get_session(session_id)
        if not session:
            return []
        msgs = session.get("messages", [])
        return msgs[-limit:] if limit else msgs

    def clear_messages(self, session_id: str):
        sessions = self._read(self.sessions_file)
        for i, s in enumerate(sessions):
            if s["id"] == session_id:
                s["messages"] = []
                s["updated_at"] = datetime.now().isoformat()
                sessions[i] = s
                self._write(self.sessions_file, sessions)
                return


store = LocalStore()
