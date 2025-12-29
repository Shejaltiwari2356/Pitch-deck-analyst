from typing import Dict

def calculate_investment_readiness(audit_report: str, market_intel: str) -> Dict[str, float]:
    """
    Analyzes agent reports to generate a 0-100 score for three key metrics.
    In a production agent, you would use an LLM to extract these scores.
    """
    
    # Placeholder logic: In a real app, Gemini would parse the reports 
    # and return these values based on identified risks.
    
    # Narrative Strength: Drops if 'Fluff' or 'Contradictions' are high
    narrative_score = 100.0
    if "fluff" in audit_report.lower() or "inconsistency" in audit_report.lower():
        narrative_score -= 25.0
        
    # Moat Score: Drops if 'Competitor' count from Tavily is high/unaddressed
    moat_score = 90.0
    if "competitor" in market_intel.lower():
        moat_score -= 30.0
        
    # Overall Confidence
    confidence_score = (narrative_score + moat_score) / 2
    
    return {
        "narrative_strength": narrative_score,
        "moat_score": moat_score,
        "confidence_score": confidence_score
    }