"""Conversation memory management with sliding window."""

from typing import Optional


class ConversationMemory:
    """Manages conversation history with a configurable max message count."""

    def __init__(self, max_messages: int = 20):
        self.max_messages = max_messages
        self.messages: list[dict] = []

    def add_message(self, role: str, content: str, **kwargs):
        msg = {"role": role, "content": content}
        msg.update(kwargs)
        self.messages.append(msg)
        # Keep window size
        if len(self.messages) > self.max_messages:
            # Always keep system message if present at index 0
            start = 1 if (self.messages and self.messages[0]["role"] == "system") else 0
            excess = len(self.messages) - self.max_messages
            self.messages = [self.messages[0]] + self.messages[start + excess:] if start else self.messages[excess:]

    def get_messages(self, include_system: bool = True) -> list[dict]:
        if include_system:
            return self.messages.copy()
        return [m for m in self.messages if m["role"] != "system"]

    def get_last_n(self, n: int) -> list[dict]:
        return self.messages[-n:] if n < len(self.messages) else self.messages.copy()

    def set_system_prompt(self, prompt: str):
        if self.messages and self.messages[0]["role"] == "system":
            self.messages[0]["content"] = prompt
        else:
            self.messages.insert(0, {"role": "system", "content": prompt})

    def restore_from_db(self, db_messages: list):
        """Restore messages from stored JSON messages."""
        for m in db_messages:
            self.messages.append({
                "role": m["role"],
                "content": m.get("content", ""),
                "tool_calls": m.get("tool_calls"),
                "tool_call_id": m.get("tool_call_id"),
                "name": m.get("tool_name"),
                "reasoning_content": m.get("reasoning_content"),
            })

    def clear(self):
        system_msg = None
        if self.messages and self.messages[0]["role"] == "system":
            system_msg = self.messages[0]
        self.messages = [system_msg] if system_msg else []

    def to_api_messages(self) -> list[dict]:
        """Convert to OpenAI API compatible format."""
        api_msgs = []
        for m in self.messages:
            api_msg = {"role": m["role"]}
            if m.get("content"):
                api_msg["content"] = m["content"]
            if m.get("tool_calls"):
                api_msg["tool_calls"] = m["tool_calls"]
            if m.get("tool_call_id"):
                api_msg["tool_call_id"] = m["tool_call_id"]
            if m.get("name"):
                api_msg["name"] = m["name"]
            # DeepSeek V4: reasoning_content must be passed back
            if m.get("reasoning_content"):
                api_msg["reasoning_content"] = m["reasoning_content"]
            api_msgs.append(api_msg)
        return api_msgs
