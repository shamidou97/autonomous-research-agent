from duckduckgo_search import DDGS
from src.tools.base import BaseTool

class SearchTool(BaseTool):
    name = "google_search"
    description = "Useful for searching the internet for current events, documentation, or facts."
    
    parameters = {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query."
            }
        },
        "required": ["query"]
    }

    def run(self, query: str):
        try:
            # FIX: Add backend="html" to bypass bot detection
            # We also try-except specifically for the generator conversion
            results = list(DDGS().text(query, max_results=3, backend="html"))
            
            if not results:
                return "No results found. The search engine returned nothing."
            
            output = []
            for res in results:
                output.append(f"Title: {res['title']}\nLink: {res['href']}\nSnippet: {res['body']}\n")
            
            return "\n".join(output)
            
        except Exception as e:
            return f"Search failed: {str(e)}"