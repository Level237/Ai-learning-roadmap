from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException

from app.schema import FAQResponse, QuestionRequest
from app.llm_client import create_gemini_client
from app.service import answer_faq_question
from app.llm_client import LLMUnavailableError
app_state = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        app_state["gemini_client"] = create_gemini_client()
        print("Client Gemini initialisé")
    except Exception as e:
        app_state["gemini_client"] = None
        print(f"Erreur Gemini : {e}")

    yield

    print("Nettoyage des ressources...")
    app_state.clear()


app = FastAPI(lifespan=lifespan)


@app.post("/ask", response_model=FAQResponse)
async def ask_question(question_request: QuestionRequest):
    gemini_client = app_state.get("gemini_client")

    if gemini_client is None:
        raise HTTPException(status_code=503, detail="Client Gemini non disponible")

    try:
        return answer_faq_question(question_request.question, gemini_client)
    
    except LLMUnavailableError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))