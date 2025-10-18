from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import asyncio
from agents.reader_agent import ReaderAgent
from agents.verifier_agent import VerifierAgent
from agents.context_agent import ContextAgent
from agents.companion_agent import CompanionAgent
from utils.cache import Cache

app = FastAPI(title="FactFlow API", version="1.0.0")

# CORS middleware for Chrome extension
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize cache
cache = Cache()

# Initialize agents
reader_agent = ReaderAgent()
verifier_agent = VerifierAgent()
context_agent = ContextAgent()
companion_agent = CompanionAgent()

class AnalysisRequest(BaseModel):
    url: str
    text: Optional[str] = None
    
class AnalysisResponse(BaseModel):
    claims: List[dict]
    verification: dict
    bias_analysis: dict
    context: dict
    explanation: str
    truth_score: int
    sources: List[dict]

@app.get("/")
async def root():
    return {
        "message": "FactFlow API - Truth, with a Human Touch",
        "version": "1.0.0",
        "status": "operational"
    }

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_content(request: AnalysisRequest):
    """
    Main endpoint: Analyzes content through multi-agent pipeline
    """
    try:
        # Check cache first
        cached_result = cache.get(request.url)
        if cached_result:
            return cached_result
        
        # Step 1: Extract claims (Reader Agent)
        claims = await reader_agent.extract_claims(request.url, request.text)
        
        # Step 2: Verify claims (Verifier Agent)
        verification = await verifier_agent.verify_claims(claims)
        
        # Step 3: Get context (Context Agent)
        context = await context_agent.get_context(claims, request.url)
        
        # Step 4: Generate empathetic explanation (Companion Agent)
        explanation = await companion_agent.generate_explanation(
            claims, verification, context
        )
        
        # Calculate truth score
        truth_score = calculate_truth_score(verification)
        
        result = {
            "claims": claims,
            "verification": verification,
            "bias_analysis": context.get("bias", {}),
            "context": context,
            "explanation": explanation,
            "truth_score": truth_score,
            "sources": verification.get("sources", [])
        }
        
        # Cache result
        cache.set(request.url, result)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy", "agents": ["reader", "verifier", "context", "companion"]}

def calculate_truth_score(verification: dict) -> int:
    """Calculate truth score from 0-100 based on verification results"""
    if not verification.get("results"):
        return 50
    
    verified_count = sum(1 for r in verification["results"] if r.get("status") == "verified")
    total = len(verification["results"])
    
    return int((verified_count / total) * 100) if total > 0 else 50

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)