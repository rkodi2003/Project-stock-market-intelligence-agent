import feedparser
import requests
from bs4 import BeautifulSoup

class NewsMCPServer:
    """
    MCP Server for News RSS feeds.
    Fetches latest news from free public sources.
    """
    
    RSS_FEEDS = {
        "reuters"  : "https://feeds.reuters.com/reuters/businessNews",
        "yahoo"    : "https://finance.yahoo.com/rss/",
        "moneycontrol": "https://www.moneycontrol.com/rss/latestnews.xml"
    }
    
    def search_news(self, query: str) -> dict:
        """Search news from Google News RSS (free)"""
        try:
            query_encoded = query.replace(" ", "+")
            url = f"https://news.google.com/rss/search?q={query_encoded}+stock+finance&hl=en"
            
            feed     = feedparser.parse(url)
            articles = []
            
            for entry in feed.entries[:5]:
                articles.append({
                    "title"     : entry.get("title", ""),
                    "summary"   : entry.get("summary", ""),
                    "published" : entry.get("published", ""),
                    "link"      : entry.get("link", "")
                })
            
            return {
                "status"   : "success",
                "source"   : "Google News RSS",
                "query"    : query,
                "articles" : articles
            }
            
        except Exception as e:
            return {"status": "failed", "reason": str(e)}