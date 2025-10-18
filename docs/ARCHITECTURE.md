Multi-Agent Pipeline
User Input (URL/Text)
    ↓
┌─────────────────────────────────────┐
│  👁️  Reader Agent                   │
│  • Extracts factual claims          │
│  • Identifies key statements         │
│  • Categorizes content type          │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│  🔍  Verifier Agent                 │
│  • Cross-checks fact databases      │
│  • Uses GPT-4 verification          │
│  • Aggregates multiple sources      │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│  🌐  Context Agent                  │
│  • Analyzes bias & sentiment        │
│  • Finds alternative perspectives   │
│  • Detects emotional manipulation   │
└──────────────┬──────────────────────┘
               ↓
┌─────────────────────────────────────┐
│  💬  Companion Agent                │
│  • Generates empathetic explanation │
│  • Provides educational context     │
│  • Suggests media literacy tips     │
└──────────────┬──────────────────────┘
               ↓
        Results to User
Tech Stack
Backend:

FastAPI: High-performance async web framework
OpenAI GPT-4: Claim verification & empathetic explanations
LangChain: Agent orchestration & RAG
Transformers: NLP models for claim extraction
TextBlob: Sentiment analysis
Newspaper3k: Article parsing
Redis: Response caching

Frontend:

Chrome Extension API: Browser integration
Vanilla JS: Lightweight, no framework overhead
Tailwind CSS: Utility-first styling

AI/ML:

RAG (Retrieval-Augmented Generation): Accurate fact verification
Multi-Agent System: Specialized AI agents for each task
Prompt Engineering: Empathetic, educational responses

