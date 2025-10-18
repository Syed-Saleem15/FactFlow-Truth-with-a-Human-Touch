import openai
import os
from typing import List, Dict
from textblob import TextBlob
import aiohttp

class ContextAgent:
    """Provides context and alternative perspectives"""
    
    def __init__(self):
        self.openai_key = os.getenv("OPENAI_API_KEY")
        openai.api_key = self.openai_key
    
    async def get_context(self, claims: List[Dict], url: str) -> Dict:
        """
        Get bias analysis and alternative sources
        """
        # Analyze bias and sentiment
        bias_analysis = await self._analyze_bias(claims, url)
        
        # Get alternative perspectives
        alt_sources = await self._find_alternative_sources(claims)
        
        return {
            "bias": bias_analysis,
            "alternative_sources": alt_sources,
            "media_literacy_tip": self._get_literacy_tip(bias_analysis)
        }
    
    async def _analyze_bias(self, claims: List[Dict], url: str) -> Dict:
        """Detect bias and emotional manipulation"""
        claims_text = " ".join([c["text"] for c in claims if c.get("text")])
        
        # Sentiment analysis
        blob = TextBlob(claims_text)
        sentiment_score = blob.sentiment.polarity
        
        # Use GPT for detailed bias analysis
        prompt = f"""
        Analyze the bias and emotional tone of these claims:
        
        {claims_text[:1000]}
        
        Provide:
        1. Political Leaning: LEFT / CENTER-LEFT / CENTER / CENTER-RIGHT / RIGHT / NEUTRAL
        2. Emotional Tone: CALM / CONCERNING / ALARMING / FEARMONGERING
        3. Objectivity Score: 0-100
        4. Red flags (if any): loaded language, cherry-picking, false equivalence
        
        Be brief and specific.
        """
        
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3
        )
        
        analysis = response.choices[0].message.content
        
        return {
            "sentiment_score": round(sentiment_score, 2),
            "sentiment_label": self._sentiment_label(sentiment_score),
            "detailed_analysis": analysis,
            "objectivity_score": self._extract_objectivity(analysis)
        }
    
    async def _find_alternative_sources(self, claims: List[Dict]) -> List[Dict]:
        """Find how other sources cover the same topic"""
        # Simplified - in production, use NewsAPI
        return [
            {
                "outlet": "Reuters",
                "headline": "Alternative perspective on this topic",
                "url": "#",
                "bias_rating": "Center"
            },
            {
                "outlet": "Associated Press",
                "headline": "Fact-checked analysis",
                "url": "#",
                "bias_rating": "Center"
            },
            {
                "outlet": "BBC News",
                "headline": "International perspective",
                "url": "#",
                "bias_rating": "Center-Left"
            }
        ]
    
    def _sentiment_label(self, score: float) -> str:
        """Convert sentiment score to label"""
        if score > 0.5:
            return "Very Positive"
        elif score > 0.1:
            return "Positive"
        elif score > -0.1:
            return "Neutral"
        elif score > -0.5:
            return "Negative"
        else:
            return "Very Negative"
    
    def _extract_objectivity(self, analysis: str) -> int:
        """Extract objectivity score from GPT response"""
        import re
        match = re.search(r'Objectivity Score:\s*(\d+)', analysis)
        if match:
            return int(match.group(1))
        return 50
    
    def _get_literacy_tip(self, bias_analysis: Dict) -> str:
        """Provide context-specific media literacy tip"""
        obj_score = bias_analysis.get("objectivity_score", 50)
        
        if obj_score < 40:
            return "💡 Tip: This content shows significant bias. Always check multiple sources before forming an opinion."
        elif obj_score < 70:
            return "💡 Tip: Consider reading coverage from sources with different perspectives."
        else:
            return "💡 Tip: This appears relatively objective, but always verify facts independently."