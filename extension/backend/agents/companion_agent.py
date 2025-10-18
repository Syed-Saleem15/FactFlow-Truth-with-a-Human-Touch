import openai
import os
from typing import Dict, List

class CompanionAgent:
    """Generates empathetic, human-friendly explanations"""
    
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY")
        openai.api_key = self.openai_key
    
    async def generate_explanation(self, claims: List[Dict], verification: Dict, context: Dict) -> str:
        """
        Create a friendly, educational explanation
        """
        # Build context for GPT
        verification_summary = self._summarize_verification(verification)
        bias_info = context.get("bias", {})
        
        prompt = f"""
        You are a friendly fact-checking companion. Explain the verification results in a warm, educational tone.
        
        CLAIMS CHECKED:
        {self._format_claims(claims)}
        
        VERIFICATION RESULTS:
        {verification_summary}
        
        BIAS ANALYSIS:
        Sentiment: {bias_info.get('sentiment_label', 'Unknown')}
        Objectivity: {bias_info.get('objectivity_score', 'N/A')}/100
        
        Write a 3-paragraph explanation:
        1. Summary: What we found (1-2 sentences)
        2. Details: Why this matters and what the evidence shows
        3. Guidance: How to think about this information
        
        Tone: Friendly, not condescending. Use "we" and "us". Be honest about uncertainties.
        Avoid: Harsh words like "fake news", "lie", "completely wrong"
        Use: "inaccurate", "misleading", "lacks evidence", "needs context"
        
        Keep it under 150 words.
        """
        
        response = openai.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": "You are a compassionate fact-checking assistant who helps people understand truth without making them feel defensive."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    def _summarize_verification(self, verification: Dict) -> str:
        """Create human-readable verification summary"""
        results = verification.get("results", [])
        if not results:
            return "No verification results available."
        
        verified = sum(1 for r in results if r.get("verdict") == "verified")
        false = sum(1 for r in results if r.get("verdict") == "false")
        disputed = sum(1 for r in results if r.get("verdict") == "disputed")
        
        return f"Verified: {verified}, False: {false}, Disputed: {disputed} out of {len(results)} claims"
    
    def _format_claims(self, claims: List[Dict]) -> str:
        """Format claims for prompt"""
        return "\n".join([f"- {c['text']}" for c in claims if c.get("text")])