import requests

class WikiMCPServer:
    """
    MCP Server for Wikipedia.
    Handles all Wikipedia API calls centrally.
    Agent never calls Wikipedia directly.
    """
    
    BASE_URL = "https://en.wikipedia.org/api/rest_v1"
    
    def get_summary(self, company_name: str) -> dict:
        """Fetch company summary from Wikipedia"""
        try:
            url = f"{self.BASE_URL}/page/summary/{company_name}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "status"  : "success",
                    "source"  : "Wikipedia",
                    "title"   : data.get("title", ""),
                    "summary" : data.get("extract", ""),
                    "url"     : data.get("content_urls", {}).get("desktop", {}).get("page", "")
                }
            else:
                return {"status": "failed", "reason": f"HTTP {response.status_code}"}
                
        except Exception as e:
            return {"status": "failed", "reason": str(e)}
    
    def search(self, query: str) -> dict:
        """Search Wikipedia for a query"""
        try:
            url = f"https://en.wikipedia.org/w/api.php"
            params = {
                "action"  : "query",
                "list"    : "search",
                "srsearch": query,
                "format"  : "json",
                "srlimit" : 3
            }
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            results = []
            for item in data.get("query", {}).get("search", []):
                results.append({
                    "title"   : item["title"],
                    "snippet" : item["snippet"]
                })
            
            return {"status": "success", "source": "Wikipedia", "results": results}
            
        except Exception as e:
            return {"status": "failed", "reason": str(e)}