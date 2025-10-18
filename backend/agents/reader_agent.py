import openai
import os
from typing import List, Dict, Optional
import re
from dotenv import load_dotenv
import requests
from bs4 import BeautifulSoup

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

class ReaderAgent:
    """Extracts factual claims from content"""
    
    def __init__(self):
        self.model = "gpt-3.5-turbo"  # Fast and affordable
    
    async def extract_claims(self, url: str, text: Optional[str] = None) -> List[Dict]:
        """Extract verifiable claims from article"""
        
        # If text provided directly, use it
        if text and len(text) > 50:
            content = text
        else:
            # Fetch from URL
            content = await self._fetch_article(url)
        
        if not content or len(content) < 50:
            return [{
                "text": "Could not extract meaningful content from this page",
                "category": "error",
                "confidence": 0.0
            }]
        
        # Use GPT to extract claims
        prompt = f"""
Analyze this article and extract 3-5 FACTUAL claims that can be verified.
Focus on specific claims about events, statistics, quotes, and scientific facts.
Ignore opinions, predictions, and general statements.

Article (first 3000 characters):
{content[:3000]}

Return ONLY a numbered list in this exact format:
1. [CLAIM TEXT] - [CATEGORY: health/politics/science/technology/general]

Example:
1. The study found coffee reduces mortality risk by 15% - [CATEGORY: health]
2. The research included 50,000 participants over 10 years - [CATEGORY: science]
"""
        
        try:
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at identifying verifiable factual claims. Extract only specific, checkable facts."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=600
            )
            
            claims_text = response.choices[0].message.content
            claims = self._parse_claims(claims_text)
            
            return claims if claims else [{
                "text": "No specific factual claims found in this content",
                "category": "none",
                "confidence": 0.5
            }]
            
        except Exception as e:
            print(f"Error extracting claims: {e}")
            return [{
                "text": f"Analysis error: {str(e)}",
                "category": "error",
                "confidence": 0.0
            }]
    
    async def _fetch_article(self, url: str) -> str:
        """Fetch and parse article content using requests + BeautifulSoup"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "header", "footer"]):
                script.decompose()
            
            # Try to find main content
            main_content = (
                soup.find('article') or 
                soup.find('main') or 
                soup.find('div', class_=re.compile('content|article|post')) or
                soup.find('body')
            )
            
            if main_content:
                # Get text
                text = main_content.get_text(separator=' ', strip=True)
                # Clean up whitespace
                text = re.sub(r'\s+', ' ', text)
                return text
            
            return ""
            
        except Exception as e:
            print(f"Error fetching article from {url}: {e}")
            return ""
    
    def _parse_claims(self, claims_text: str) -> List[Dict]:
        """Parse GPT response into structured claims"""
        claims = []
        lines = claims_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Match: "1. Claim text - [CATEGORY: type]"
            match = re.search(r'^\d+\.\s*(.+?)\s*-\s*\[CATEGORY:\s*(\w+)\]', line, re.IGNORECASE)
            
            if match:
                claim_text = match.group(1).strip()
                category = match.group(2).strip().lower()
                
                claims.append({
                    "text": claim_text,
                    "category": category,
                    "confidence": 0.9
                })
            elif line[0].isdigit() and '.' in line[:5]:
                # Fallback: extract any numbered line
                claim_text = re.sub(r'^\d+\.?\s*', '', line)
                # Remove category if present but not in correct format
                claim_text = re.sub(r'\s*-\s*\[.*?\]', '', claim_text)
                
                if len(claim_text) > 15:  # Ignore very short lines
                    claims.append({
                        "text": claim_text.strip(),
                        "category": "general",
                        "confidence": 0.7
                    })
        
        return claims