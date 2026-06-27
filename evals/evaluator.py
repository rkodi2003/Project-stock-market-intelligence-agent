class Evaluator:
    """
    Evals - Measures quality of agent responses.
    Scores answers on multiple dimensions.
    """
    
    def evaluate(self, query: str, response: str, sources: list) -> dict:
        
        scores = {}
        
        # 1. Relevance — does answer mention the query topic?
        query_words   = set(query.lower().split())
        response_words = set(response.lower().split())
        overlap        = query_words & response_words
        scores["relevance"] = min(len(overlap) / max(len(query_words), 1), 1.0)
        
        # 2. Length — is answer detailed enough?
        word_count = len(response.split())
        if word_count > 200:
            scores["completeness"] = 1.0
        elif word_count > 100:
            scores["completeness"] = 0.7
        elif word_count > 50:
            scores["completeness"] = 0.5
        else:
            scores["completeness"] = 0.2
        
        # 3. Source coverage — did we use multiple sources?
        successful_sources = [s for s in sources if s.get("status") == "success"]
        scores["source_coverage"] = min(len(successful_sources) / 3, 1.0)
        
        # 4. Confidence — based on all scores
        overall = sum(scores.values()) / len(scores)
        scores["overall_confidence"] = round(overall, 2)
        
        return {
            "scores"          : scores,
            "confidence_pct"  : f"{round(overall * 100)}%",
            "quality"         : "HIGH" if overall > 0.7 else "MEDIUM" if overall > 0.5 else "LOW",
            "sources_used"    : len(successful_sources),
            "recommendation"  : "Safe to use" if overall > 0.7 else "Review recommended"
        }