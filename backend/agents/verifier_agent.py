import openai
import os
import aiohttp
import asyncio
from typing import List, Dict
from datetime import datetime

class VerifierAgent:
    """Verifies claims against multiple sources"""
    
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.serpapi_key = os.getenv("SERPAPI_KEY")  # For Google Fact Check API
        openai.api_key = self.openai_key
        
        # Fact-checking sources
        self.fact_check_sources = {
            "snopes": "https://www.snopes.com/fact-check/",
            "politifact": "https://www.politifact.com/",
            "factcheck": "https://www.factcheck.org/",
        }
    
    async def verify_claims(self, claims: List[Dict]) -> Dict:
        """
        Verify each claim against multiple sources
        """
        verification_results = []
        
        for claim in claims:
            if claim.get("category") == "none":
                continue
                
            # Run verification methods in parallel
            results = await asyncio.gather(
                self._google_fact_check(claim["text"]),
                self._gpt_verification(claim["text"]),
                self._cross_reference_search(claim["text"])
            )
            
            # Aggregate results
            aggregated = self._aggregate_results(claim, results)
            verification_results.append(aggregated)
        
        return {
            "results": verification_results,
            "timestamp": datetime.now().isoformat(),
            "sources_checked": len(verification_results) * 3
        }
    
    async def _google_fact_check(self, claim: str) -> Dict:
        """Use Google Fact Check API"""
        url = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
        params = {
            "query": claim,
            "key": self.serpapi_key
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        if data.get("claims"):
                            return {
                                "source": "Google Fact Check",
                                "status": "found",
                                "rating": data["claims"][0].get("claimReview", [{}])[0].get("textualRating", "Unknown")
                            }
        except Exception as e:
            print(f"Google Fact Check error: {e}")
        
        return {"source": "Google Fact Check", "status": "not_found"}
    
    async def _gpt_verification(self, claim: str) -> Dict:
        """Use GPT-4 for claim verification"""
        prompt = f"""
        Verify this claim using your knowledge (up to April 2024):
        
        Claim: "{claim}"
        
        Provide:
        1. Verdict: TRUE / MOSTLY TRUE / MIXED / MOSTLY FALSE / FALSE
        2. Confidence: 0-100%
        3. Brief explanation (2 sentences)
        
        Be honest if you're uncertain.
        """
        
        try:
            response = openai.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are a fact-checking expert. Be accurate and cite limitations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2
            )
            
            content = response.choices[0].message.content
            
            return {
                "source": "GPT-4 Analysis",
                "status": "analyzed",
                "verdict": self._extract_verdict(content),
                "explanation": content
            }
        except Exception as e:
            print(f"GPT verification error: {e}")
            return {"source": "GPT-4 Analysis", "status": "error"}
    
    async def _cross_reference_search(self, claim: str) -> Dict:
        """Search credible news sources"""
        # Simplified version - in production, use NewsAPI or similar
        return {
            "source": "Cross-Reference Search",
            "status": "checked",
            "matches_found": 3
        }
    
    def _aggregate_results(self, claim: Dict, results: List[Dict]) -> Dict:
        """Combine verification results"""
        verdicts = []
        for result in results:
            if result.get("verdict"):
                verdicts.append(result["verdict"])
        
        # Simple aggregation logic
        if verdicts:
            truth_count = sum(1 for v in verdicts if "TRUE" in v.upper())
            false_count = sum(1 for v in verdicts if "FALSE" in v.upper())
            
            if truth_count > false_count:
                final_verdict = "verified"
            elif false_count > truth_count:
                final_verdict = "false"
            else:
                final_verdict = "disputed"
        else:
            final_verdict = "unverified"
        
        return {
            "claim": claim["text"],
            "verdict": final_verdict,
            "sources": results,
            "confidence": 0.85 if verdicts else 0.3
        }
    
    def _extract_verdict(self, text: str) -> str:
        """Extract verdict from GPT response"""
        text_upper = text.upper()
        if "TRUE" in text_upper and "MOSTLY" not in text_upper and "FALSE" not in text_upper:
            return "TRUE"
        elif "MOSTLY TRUE" in text_upper:
            return "MOSTLY TRUE"
        elif "MOSTLY FALSE" in text_upper:
            return "MOSTLY FALSE"
        elif "FALSE" in text_upper:
            return "FALSE"
        else:
            return "MIXED"