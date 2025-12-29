import os
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

def perform_market_check(startup_name: str, industry: str):
    """
    Live web search for competitors. 
    Returns a dictionary so the agent can iterate through it.
    """
    api_key = os.getenv("TAVILY_API_KEY")
    client = TavilyClient(api_key=api_key)
    
    query = f"Top competitors and recent funding rounds 2025 for {startup_name} in {industry}"
    
    try:
        # We return the full response dictionary from Tavily
        search_result = client.search(query=query, search_depth="advanced", max_results=5)
        return search_result 
    except Exception as e:
        # If it fails, we return a dictionary with an empty list to prevent crashes
        return {"results": [], "error": str(e)}