from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from analyzer import RepositoryAnalyzer
from rag_handler import index_code_files, ask_question
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request models
class AnalyzeRequest(BaseModel):
    url: str

class ChatRequest(BaseModel):
    repo_url: str
    question: str

# Response models
class AnalysisResponse(BaseModel):
    success: bool
    data: dict = None
    error: str = None

class ChatResponse(BaseModel):
    answer: str
    relevant_files: list
    relevance_scores: list


@app.post("/analyze")
async def analyze(request: AnalyzeRequest):
    """Analyze a GitHub repository and index its code for RAG."""
    try:
        analyzer = RepositoryAnalyzer()
        
        # Get analysis results
        analysis_result = analyzer.analyze(request.url)
        
        # Extract repo name from URL
        repo_name = request.url.replace("https://github.com/", "").strip("/")
        
        # 🔴 YE NAYA PART - INDEX CODE FILES:
        if "code_files" in analysis_result:
            index_code_files(repo_name, analysis_result["code_files"])
        
        # Don't return code_files in the response (too large)
        analysis_result.pop("code_files", None)
        
        return AnalysisResponse(
            success=True,
            data=analysis_result
        )
    except Exception as e:
        return AnalysisResponse(
            success=False,
            error=str(e)
        )


@app.post("/ask")
async def chat(request: ChatRequest):
    """Ask a question about an analyzed repository using RAG."""
    try:
        # Extract repo name from URL
        repo_name = request.repo_url.replace("https://github.com/", "").strip("/")
        
        # Call RAG handler
        result = ask_question(repo_name, request.question)
        
        return ChatResponse(
            answer=result["answer"],
            relevant_files=result["relevant_files"],
            relevance_scores=result["relevance_scores"]
        )
    except Exception as e:
        return ChatResponse(
            answer=f"❌ Error: {str(e)}",
            relevant_files=[],
            relevance_scores=[]
        )


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok"}