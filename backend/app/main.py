from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import router as api_router

app = FastAPI(title="LLM Data Analyst API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")

@app.get("/")
def read_root():
    return {"message": "LLM Data Analyst API is running", "provider": settings.PROVIDER}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/test-llm")
async def test_llm(prompt: str = "Hello, who are you?"):
 
    from app.core.llm_gateway import get_llm_model
    from langchain_core.messages import HumanMessage

    try:
        llm = get_llm_model()
        response = llm.invoke([HumanMessage(content=prompt)])
        return {"response": response.content}
    except Exception as e:
        return {"error": str(e)}
