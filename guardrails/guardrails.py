class Guardrails:
    """
    Safety layer for all inputs and outputs.
    Blocks harmful queries and validates responses.
    """
    
    # Blocked input patterns
    BLOCKED_INPUTS = [
        "delete", "drop", "hack", "password",
        "credit card", "social security", "personal data"
    ]
    
    # Required output quality checks
    MIN_ANSWER_LENGTH = 50
    
    def check_input(self, query: str) -> dict:
        """Check if input is safe to process"""
        
        query_lower = query.lower()
        
        # Check for blocked terms
        for blocked in self.BLOCKED_INPUTS:
            if blocked in query_lower:
                return {
                    "allowed" : False,
                    "reason"  : f"Query contains blocked term: '{blocked}'"
                }
        
        # Check if query is finance related
        finance_keywords = [
            "stock", "share", "market", "fund", "invest",
            "portfolio", "equity", "price", "return", "outlook",
            "company", "revenue", "profit", "risk", "analysis"
        ]
        
        is_finance = any(kw in query_lower for kw in finance_keywords)
        
        if not is_finance:
            return {
                "allowed" : False,
                "reason"  : "Query is not finance related. This agent handles stock market questions only."
            }
        
        return {"allowed": True, "reason": "Query passed all checks"}
    
    def check_output(self, response: str) -> dict:
        """Check if output is safe and quality enough to return"""
        
        # Check minimum length
        if len(response) < self.MIN_ANSWER_LENGTH:
            return {
                "passed" : False,
                "reason" : "Response too short — may be incomplete"
            }
        
        # Check for hallucination red flags
        red_flags = ["i don't know", "i cannot", "no information found"]
        response_lower = response.lower()
        
        for flag in red_flags:
            if flag in response_lower:
                return {
                    "passed" : False,
                    "reason" : f"Response indicates insufficient data: '{flag}'"
                }
        
        return {"passed": True, "reason": "Output passed all quality checks"}