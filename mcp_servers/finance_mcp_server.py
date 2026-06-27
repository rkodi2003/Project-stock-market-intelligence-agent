import yfinance as yf

class FinanceMCPServer:
    """
    MCP Server for Yahoo Finance.
    Handles all financial data retrieval centrally.
    """
    
    def get_stock_info(self, ticker: str) -> dict:
        """Fetch stock info from Yahoo Finance"""
        try:
            stock = yf.Ticker(ticker)
            info  = stock.info
            
            return {
                "status"          : "success",
                "source"          : "Yahoo Finance",
                "ticker"          : ticker,
                "company_name"    : info.get("longName", "N/A"),
                "current_price"   : info.get("currentPrice", "N/A"),
                "market_cap"      : info.get("marketCap", "N/A"),
                "pe_ratio"        : info.get("trailingPE", "N/A"),
                "52w_high"        : info.get("fiftyTwoWeekHigh", "N/A"),
                "52w_low"         : info.get("fiftyTwoWeekLow", "N/A"),
                "revenue"         : info.get("totalRevenue", "N/A"),
                "profit_margin"   : info.get("profitMargins", "N/A"),
                "recommendation"  : info.get("recommendationKey", "N/A"),
                "sector"          : info.get("sector", "N/A"),
                "summary"         : info.get("longBusinessSummary", "N/A")
            }
            
        except Exception as e:
            return {"status": "failed", "reason": str(e)}
    
    def get_recent_news(self, ticker: str) -> dict:
        """Fetch recent news for a stock"""
        try:
            stock = yf.Ticker(ticker)
            news  = stock.news[:5]
            
            articles = []
            for item in news:
                articles.append({
                    "title"     : item.get("title", ""),
                    "publisher" : item.get("publisher", ""),
                    "summary"   : item.get("summary", "")
                })
            
            return {
                "status"   : "success",
                "source"   : "Yahoo Finance News",
                "ticker"   : ticker,
                "articles" : articles
            }
            
        except Exception as e:
            return {"status": "failed", "reason": str(e)}