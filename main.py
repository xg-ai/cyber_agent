"""
ShadowMind - Cybersecurity AI Agent
Entry point: python main.py
"""

import os
import sys
import yaml
import uvicorn
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from api.routes import router as api_router

# Ensure project root in path
sys.path.insert(0, str(Path(__file__).parent))

# Load configuration
CONFIG_PATH = Path(__file__).parent / "config.yaml"


def load_config():
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    return {}


config = load_config()
server_config = config.get("server", {})
deepseek_config = config.get("deepseek", {})

# Check API key
api_key = deepseek_config.get("api_key", "")
if api_key == "sk-your-deepseek-api-key-here":
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")

if not api_key:
    print("=" * 60)
    print("  NOTICE: DeepSeek API key not configured!")
    print("  Edit config.yaml or set DEEPSEEK_API_KEY env variable.")
    print("  The app will start but chat won't work until configured.")
    print("=" * 60)

# Create FastAPI app
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    from tools import register_all_tools
    register_all_tools()
    print(f" ShadowMind Cybersecurity Agent started!")
    print(f"   Open http://localhost:{server_config.get('port', 8080)} in your browser")
    yield

app = FastAPI(
    title="ShadowMind - Cybersecurity AI Agent",
    description="An intelligent cybersecurity assistant with tools, knowledge base, and agent capabilities",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes
app.include_router(api_router, prefix="/api")

# Serve static UI files
ui_dir = Path(__file__).parent / "ui"
if ui_dir.exists():
    app.mount("/", StaticFiles(directory=str(ui_dir), html=True), name="ui")


if __name__ == "__main__":
    port = server_config.get("port", 8080)
    host = server_config.get("host", "0.0.0.0")

    print(r"""
   _____ __              __           ___  _           __
  / ___// /_  ____ _____/ /__  ____  /   \(_)___  ____/ /
  \__ \/ __ \/ __ `/ __  / _ \/ __ \/ /| / / __ \/ __  /
 ___/ / / / / /_/ / /_/ /  __/ / / / ___ / / / / /_/ /
/____/_/ /_/\__,_/\__,_/\___/_/ /_/_/  |_/_/ /_/\__,_/

       Cybersecurity AI Agent v1.0
    """)

    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=False,
        log_level="info",
    )
