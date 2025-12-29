from app.tools.market_search import perform_market_check

async def run_research(startup_name: str, context: str):
    """
    Agent node that processes the dictionary from the search tool.
    """
    results = perform_market_check(startup_name, context)
    
    # Check if 'results' is a dictionary and has the key 'results'
    if isinstance(results, dict) and 'results' in results:
        report = "### 🌍 Real-Time Market Findings (2025)\n"
        if not results['results']:
            return "No major competitors found in recent 2025 web data."
            
        for res in results['results']:
            title = res.get('title', 'No Title')
            content = res.get('content', 'No Content available')
            url = res.get('url', '#')
            report += f"- **{title}**: {content[:200]}... [Source]({url})\n"
        return report
    else:
        return f"Market research encountered an issue: {results}"