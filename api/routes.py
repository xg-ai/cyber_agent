"""FastAPI routes for the cybersecurity agent."""

import asyncio
import json
import queue
import traceback
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional

from storage.local_store import store
from knowledge.manager import knowledge_manager
from agent.tools_registry import tool_registry
from tools import register_all_tools

# Register all tools on startup
register_all_tools()

router = APIRouter()

# In-memory registry of running agents for SSE
_active_agents: dict[str, object] = {}


# ---- Request/Response Models ----

class CreateAgentRequest(BaseModel):
    name: str = "Security Agent"
    model: str = "deepseek-chat"
    system_prompt: str = ""
    knowledge_bases: list[str] = []
    tools: list[str] = []


class UpdateAgentRequest(BaseModel):
    name: Optional[str] = None
    model: Optional[str] = None
    system_prompt: Optional[str] = None
    knowledge_bases: Optional[list[str]] = None
    tools: Optional[list[str]] = None


class CreateSessionRequest(BaseModel):
    agent_id: str
    title: str = "New Chat"


class ChatRequest(BaseModel):
    agent_id: str
    message: str
    session_id: Optional[str] = None
    knowledge_bases: Optional[list[str]] = None


# ---- Agent CRUD ----

@router.get("/agents")
async def list_agents():
    return {"data": store.list_agents()}


@router.post("/agents")
async def create_agent(req: CreateAgentRequest):
    agent = store.create_agent(req.model_dump())
    return {"data": agent}


@router.get("/agents/{agent_id}")
async def get_agent(agent_id: str):
    agent = store.get_agent(agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")
    return {"data": agent}


@router.put("/agents/{agent_id}")
async def update_agent(agent_id: str, req: UpdateAgentRequest):
    agent = store.update_agent(agent_id, req.model_dump(exclude_none=True))
    if not agent:
        raise HTTPException(404, "Agent not found")
    return {"data": agent}


@router.delete("/agents/{agent_id}")
async def delete_agent(agent_id: str):
    store.delete_agent(agent_id)
    return {"message": "deleted"}


# ---- Session CRUD ----

@router.get("/sessions")
async def list_sessions(agent_id: Optional[str] = None):
    return {"data": store.list_sessions(agent_id)}


@router.post("/sessions")
async def create_session(req: CreateSessionRequest):
    session = store.create_session(req.model_dump())
    return {"data": session}


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    session = store.get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")
    return {"data": session}


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    store.delete_session(session_id)
    return {"message": "deleted"}


@router.get("/sessions/{session_id}/messages")
async def get_messages(session_id: str, limit: int = 40):
    return {"data": store.get_messages(session_id, limit)}


# ---- Knowledge Bases ----

@router.get("/knowledge-bases")
async def list_knowledge_bases():
    return {"data": knowledge_manager.list_knowledge_bases()}


@router.get("/knowledge-bases/{kb_id}")
async def get_knowledge_base(kb_id: str):
    content = knowledge_manager.get_content(kb_id)
    if content is None:
        raise HTTPException(404, "Knowledge base not found")
    return {"data": {"id": kb_id, "content": content}}


@router.get("/knowledge-bases/{kb_id}/summary")
async def get_knowledge_base_summary(kb_id: str):
    summary = knowledge_manager.get_summary(kb_id)
    if summary is None:
        raise HTTPException(404, "Knowledge base not found")
    return {"data": {"id": kb_id, "summary": summary}}


@router.post("/knowledge-bases/search")
async def search_knowledge_bases(query: str = "", domain: Optional[str] = None):
    if not query:
        raise HTTPException(400, "Query is required")
    return {"data": {"query": query, "results": knowledge_manager.search(query, domain)}}


# ---- Tools ----

@router.get("/tools")
async def list_tools():
    return {"data": tool_registry.list_tools()}


# ---- SSE Chat ----

@router.get("/chat/connect/{session_id}")
async def chat_connect(request: Request, session_id: str):
    """SSE endpoint for chat streaming."""
    session = store.get_session(session_id)
    if not session:
        raise HTTPException(404, "Session not found")

    async def event_stream():
        # Reuse existing queue if chat_send already created one
        if session_id in _active_agents:
            event_queue = _active_agents[session_id]
        else:
            event_queue = asyncio.Queue()
            _active_agents[session_id] = event_queue

        try:
            while True:
                if await request.is_disconnected():
                    break

                try:
                    event = await asyncio.wait_for(event_queue.get(), timeout=30)
                except asyncio.TimeoutError:
                    # Send heartbeat
                    yield f"data: {json.dumps({'type': 'heartbeat'})}\n\n"
                    continue

                yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"

        except asyncio.CancelledError:
            pass
        finally:
            _active_agents.pop(session_id, None)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


@router.post("/chat/send")
async def chat_send(req: ChatRequest):
    """Send a message and get the agent running."""
    from agent.core import CyberSecurityAgent
    from openai import AsyncOpenAI
    import yaml

    # Load config
    config_path = Path(__file__).parent.parent / "config.yaml"
    if config_path.exists():
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
    else:
        config = {}

    deepseek_config = config.get("deepseek", {})
    agent_config = config.get("agent", {})

    # Get API key from config or environment
    api_key = deepseek_config.get("api_key", "")
    if api_key == "sk-your-deepseek-api-key-here":
        import os
        api_key = os.environ.get("DEEPSEEK_API_KEY", "")

    # Use httpx with proxy disabled (Windows system proxy may be set but not running)
    import httpx
    http_client = httpx.AsyncClient(proxy=None, trust_env=False)
    client = AsyncOpenAI(
        api_key=api_key or "sk-placeholder",
        base_url=deepseek_config.get("base_url", "https://api.deepseek.com"),
        http_client=http_client,
    )

    # Get agent config
    agent = store.get_agent(req.agent_id)
    if not agent:
        raise HTTPException(404, "Agent not found")

    # Load knowledge base content
    kb_content = ""
    kbs = req.knowledge_bases or agent.get("knowledge_bases", [])
    for kb_id in kbs:
        content = knowledge_manager.get_content(kb_id)
        if content:
            kb_content += f"\n---\n{content}\n---\n"

    # Create session if needed
    # The session is created from the frontend before sending messages

    # Create agent instance
    cybersec_agent = CyberSecurityAgent(
        client=client,
        model=agent.get("model", deepseek_config.get("model", "deepseek-chat")),
        max_steps=agent_config.get("max_steps", 15),
        memory_size=agent_config.get("memory_size", 20),
        temperature=agent_config.get("temperature", 0.7),
        max_tokens=agent_config.get("max_tokens", 4096),
        system_prompt=agent.get("system_prompt", ""),
        knowledge_bases=kbs,
        tool_names=agent.get("tools") or None,
        reasoning_effort=deepseek_config.get("reasoning_effort"),
        thinking_enabled=deepseek_config.get("thinking_enabled", False),
    )

    if kb_content:
        cybersec_agent.set_knowledge_context(kb_content)

    # Find or create session
    if req.session_id:
        current_session = store.get_session(req.session_id)
        if not current_session:
            raise HTTPException(404, "Session not found")
    else:
        sessions = store.list_sessions(req.agent_id)
        current_session = sessions[0] if sessions else store.create_session({"agent_id": req.agent_id})

    session_id = current_session["id"]

    # Restore conversation history
    db_messages = store.get_messages(session_id)
    if db_messages:
        cybersec_agent.memory.restore_from_db(db_messages)

    # Save user message
    store.add_message(session_id, {"role": "user", "content": req.message})

    # Pre-create event queue so events are buffered even before SSE connects
    if session_id not in _active_agents:
        _active_agents[session_id] = asyncio.Queue()

    # Set up event callback to push to SSE clients
    async def event_callback(event_type: str, data: dict):
        q = _active_agents.get(session_id)
        if q:
            await q.put({"type": f"ai_{event_type}", "data": data})

    cybersec_agent.on_event(event_callback)

    # Run agent in background
    async def run_and_save():
        try:
            answer = await cybersec_agent.run(req.message)
            store.add_message(session_id, {"role": "assistant", "content": answer})
        except Exception as e:
            error_msg = f"Agent error: {str(e)}\n{traceback.format_exc()}"
            store.add_message(session_id, {"role": "assistant", "content": error_msg})
            q = _active_agents.get(session_id)
            if q:
                await q.put({"type": "error", "data": {"message": str(e)}})

    asyncio.create_task(run_and_save())

    return {
        "message": "processing",
        "session_id": session_id,
    }


# ---- Config ----

@router.get("/config")
async def get_config(request: Request):
    """Return config without the API key."""
    config_path = Path(__file__).parent.parent / "config.yaml"
    if config_path.exists():
        import yaml
        with open(config_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        # Hide API key
        if "deepseek" in config:
            key = config["deepseek"].get("api_key", "")
            if key and key != "sk-your-deepseek-api-key-here":
                config["deepseek"]["api_key"] = key[:8] + "..." + key[-4:]
            else:
                config["deepseek"]["api_key"] = ""
        return {"data": config}
    return {"data": {}}
