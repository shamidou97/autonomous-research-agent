import os
import time
import httpx  # <--- Logic for Manual Mode
from qdrant_client import QdrantClient, models
from openai import OpenAI
from src.tools.base import BaseTool

class MemoryTool(BaseTool):
    name = "memory_tool"
    description = "Useful for saving important information to long-term memory or searching past memories."
    
    parameters = {
        "type": "object",
        "properties": {
            "action": {
                "type": "string",
                "enum": ["save", "search"],
                "description": "Choose 'save' to store info, or 'search' to retrieve info."
            },
            "text": {
                "type": "string",
                "description": "The text to save (if saving) or the query to search for (if searching)."
            }
        },
        "required": ["action", "text"]
    }

    def __init__(self):
        self.openai = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.collection_name = "agent_memory"
        # Ensure URL is clean (no trailing slash)
        base_url = os.getenv("QDRANT_URL", "http://qdrant_db:6333")
        self.qdrant_url = base_url.rstrip("/")
        
        print("DEBUG: Connecting to Qdrant...", flush=True)
        # RETRY LOOP
        for i in range(10):
            try:
                self.qdrant = QdrantClient(url=self.qdrant_url)
                # Test Connection
                try:
                    self.qdrant.get_collection(self.collection_name)
                except Exception:
                    self.qdrant.create_collection(
                        collection_name=self.collection_name,
                        vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE)
                    )
                print("DEBUG: Connected successfully!", flush=True)
                return
            except Exception as e:
                print(f"DEBUG: Waiting for DB... ({e})", flush=True)
                time.sleep(2)

    def _get_embedding(self, text):
        response = self.openai.embeddings.create(
            input=text,
            model="text-embedding-3-small"
        )
        return response.data[0].embedding

    def run(self, action: str, text: str):
        try:
            vector = self._get_embedding(text)
            
            if action == "save":
                point_id = abs(hash(text)) % (10**10) 
                self.qdrant.upsert(
                    collection_name=self.collection_name,
                    points=[
                        models.PointStruct(
                            id=point_id, 
                            vector=vector,
                            payload={"content": text}
                        )
                    ]
                )
                return "Memory saved successfully."
                
            elif action == "search":
                # --- UNIVERSAL SEARCH LOGIC ---
                try:
                    # Method 1: The Modern Way
                    hits = self.qdrant.search(
                        collection_name=self.collection_name,
                        query_vector=vector,
                        limit=3
                    )
                    results = [hit.payload['content'] for hit in hits]
                    
                except AttributeError:
                    # Method 2: The "Manual Mode" (Raw HTTP Fallback)
                    # This bypasses the broken Python library version entirely.
                    print("DEBUG: Library failed, using Raw HTTP...", flush=True)
                    url = f"{self.qdrant_url}/collections/{self.collection_name}/points/search"
                    payload = {
                        "vector": vector,
                        "limit": 3,
                        "with_payload": True
                    }
                    # Send direct POST request to DB
                    resp = httpx.post(url, json=payload, timeout=5.0)
                    resp.raise_for_status()
                    data = resp.json()
                    # Parse the raw JSON response
                    results = [item['payload']['content'] for item in data['result']]

                if not results:
                    return "No relevant memories found."
                
                return "\n".join([f"- {r}" for r in results])
                
        except Exception as e:
            return f"Memory Error: {str(e)}"