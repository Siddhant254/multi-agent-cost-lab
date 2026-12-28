# LLM factory - creates Ollama model instance for any agent
# Central place to change temperature, model settings etc.

from langchain_ollama import ChatOllama
from src.core.config import OLLAMA_BASE_URL

def get_llm(model_name: str, temperature: float = 0.7):
    """
    Returns a ChatOllama instance for the given model.
    temperature: 0 = fixed answer, 1 = creative answer
    """
    return ChatOllama(
        model=model_name,
        base_url=OLLAMA_BASE_URL,
        temperature=temperature,
    )