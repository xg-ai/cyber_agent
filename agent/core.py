"""Core agent implementing the Think-Execute loop."""

import json
import asyncio
from typing import Optional, Callable
from openai import AsyncOpenAI

from .memory import ConversationMemory
from .tools_registry import tool_registry
from .prompts import BASE_SYSTEM_PROMPT, THINK_PROMPT


class CyberSecurityAgent:
    """Main agent with Think-Execute loop, similar to JChatMind's agent pattern."""

    def __init__(
        self,
        client: AsyncOpenAI,
        model: str = "deepseek-chat",
        max_steps: int = 15,
        memory_size: int = 20,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system_prompt: str = "",
        knowledge_bases: list = None,
        tool_names: list = None,
        reasoning_effort: str = None,
        thinking_enabled: bool = False,
    ):
        self.client = client
        self.model = model
        self.max_steps = max_steps
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.custom_system_prompt = system_prompt
        self.knowledge_bases = knowledge_bases or []
        self.tool_names = tool_names or list(tool_registry._tools.keys())
        self.memory = ConversationMemory(max_messages=memory_size)
        self._on_event: Optional[Callable] = None
        self._knowledge_content: str = ""
        self.reasoning_effort = reasoning_effort
        self.thinking_enabled = thinking_enabled

    def on_event(self, callback: Callable):
        """Register SSE event callback."""
        self._on_event = callback

    async def _emit(self, event_type: str, data: dict):
        if self._on_event:
            await self._on_event(event_type, data)

    def _build_system_prompt(self) -> str:
        kb_desc = "No knowledge bases loaded."
        if self._knowledge_content:
            kb_desc = self._knowledge_content
        elif self.knowledge_bases:
            kb_desc = f"Knowledge bases available: {', '.join(self.knowledge_bases)}"

        tools_desc = tool_registry.get_tools_description(self.tool_names)

        base = self.custom_system_prompt or BASE_SYSTEM_PROMPT
        return base.format(kb_description=kb_desc) + "\n\n" + THINK_PROMPT.format(tools_description=tools_desc)

    def set_knowledge_context(self, content: str):
        self._knowledge_content = content

    async def run(self, user_input: str) -> str:
        """Execute the Think-Execute loop."""
        self.memory.add_message("user", user_input)

        # Build system prompt for this run
        system_prompt = self._build_system_prompt()
        self.memory.set_system_prompt(system_prompt)

        final_answer = ""

        for step in range(self.max_steps):
            await self._emit("thinking", {"step": step + 1, "max_steps": self.max_steps})

            # --- THINK Phase ---
            try:
                # Build API call params
                api_params = {
                    "model": self.model,
                    "messages": self.memory.to_api_messages(),
                    "tools": tool_registry.get_openai_tools(self.tool_names) or None,
                    "temperature": self.temperature,
                    "max_tokens": self.max_tokens,
                }
                # DeepSeek V4 specific: reasoning_effort + thinking go into extra_body
                extra = {}
                if self.reasoning_effort:
                    extra["reasoning_effort"] = self.reasoning_effort
                if self.thinking_enabled:
                    extra["thinking"] = {"type": "enabled"}
                if extra:
                    api_params["extra_body"] = extra

                response = await self.client.chat.completions.create(**api_params)
            except Exception as e:
                error_msg = f"LLM call failed: {str(e)}"
                await self._emit("error", {"message": error_msg})
                self.memory.add_message("assistant", error_msg)
                return error_msg

            choice = response.choices[0]
            message = choice.message

            # Capture V4 reasoning_content if present
            reasoning = getattr(message, "reasoning_content", None)

            # If no tool calls, this is the final answer
            if not message.tool_calls:
                content = message.content or ""
                self.memory.add_message("assistant", content, reasoning_content=reasoning)
                final_answer = content
                await self._emit("done", {"answer": content, "steps": step + 1})
                return final_answer

            # --- EXECUTE Phase ---
            # Record the assistant's tool call decision
            tool_calls_data = []
            for tc in message.tool_calls:
                tool_calls_data.append({
                    "id": tc.id,
                    "type": "function",
                    "function": {
                        "name": tc.function.name,
                        "arguments": tc.function.arguments,
                    }
                })

            self.memory.add_message("assistant", message.content or "", tool_calls=tool_calls_data, reasoning_content=reasoning)

            # Check for terminate
            for tc in message.tool_calls:
                if tc.function.name == "terminate":
                    args = json.loads(tc.function.arguments)
                    final_answer = args.get("answer", args.get("message", "Task completed."))
                    self.memory.add_message(
                        "tool", final_answer, tool_call_id=tc.id, name="terminate"
                    )
                    await self._emit("done", {"answer": final_answer, "steps": step + 1})
                    return final_answer

            # Execute tools
            await self._emit("executing", {
                "tools": [tc.function.name for tc in message.tool_calls]
            })

            for tc in message.tool_calls:
                tool_name = tc.function.name
                try:
                    args = json.loads(tc.function.arguments)
                except json.JSONDecodeError:
                    args = {}

                await self._emit("tool_start", {"tool": tool_name, "args": args})

                result = await tool_registry.execute_async(tool_name, args)

                await self._emit("tool_result", {"tool": tool_name, "result": result})

                self.memory.add_message(
                    "tool",
                    result,
                    tool_call_id=tc.id,
                    name=tool_name,
                )

        # Max steps reached
        final_answer = "Analysis completed (max steps reached). Please review the tool results above."
        await self._emit("done", {"answer": final_answer, "steps": self.max_steps})
        return final_answer
