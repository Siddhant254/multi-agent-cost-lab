# Central config - reads all settings from .env file
# Every agent will import from here, no hardcoding anywhere

import os
from dotenv import load_dotenv

# Load variables from .env into environment
load_dotenv()

# Tavily API key for Researcher agent
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

# Model names for each agent - this is model routing
ROUTER_MODEL = os.getenv("ROUTER_MODEL", "qwen3:1.7b")
WRITER_MODEL = os.getenv("WRITER_MODEL", "qwen3:1.7b")
REVIEWER_MODEL = os.getenv("REVIEWER_MODEL", "qwen3:1.7b")
SUPERVISOR_MODEL = os.getenv("SUPERVISOR_MODEL", "qwen3:1.7b")

# Ollama server address
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")