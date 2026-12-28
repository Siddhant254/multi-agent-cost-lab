# Tavily search tool - used by Researcher agent to collect information
# Kept separate from agent so search provider can be changed later

from langchain_tavily import TavilySearch
from src.core.config import TAVILY_API_KEY

def get_search_tool(max_results: int = 3):
    """
    Returns Tavily search tool.
    max_results: kitne result laane hain - zyada result matlab zyada token matlab zyada cost
    """
    return TavilySearch(
        tavily_api_key=TAVILY_API_KEY,
        max_results=max_results,
    )