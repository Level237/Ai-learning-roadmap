from fastapi import FastAPI,HTTPException
from google import genai
from dotenv import load_dotenv
from contextlib import asynccontextmanager
import os
from app.schema import FAQResponse,QuestionRequest
import json 
from app.config import Config
from app.retriever import load_faq
from app.llm_client import create_gemini_client
from app.service import answer_faq_question
app_state = {}

load_dotenv()

@asynccontextmanager

async def lifespan(app:FastAPI):
    print("Chargement de la faq....")
    
    
    try:
        app_state['faq'] = load_faq(Config.FAQ_DATA_PATH)
            
    except FileNotFoundError:
        app_state["faq"] = []
        print("Erreur : Fichier faq_data.json introuvable.")
    
    
    try:
        app_state['gemini_client'] = create_gemini_client()
        print("Client gemini initialisé")
        
    except Exception as e:
        app_state["gemini_client"] = None
        print(f"Erreur Gemini : {e}")
        
    yield
    
    print("Nettoyage des ressources...")
    
    app_state.clear()
    
        
    
app=FastAPI(lifespan=lifespan)


@app.post("/ask", response_model=FAQResponse)
async def ask_question(question_request: QuestionRequest):
    gemini_client = app_state.get("gemini_client")
    faq = app_state.get("faq")
    
    # Vérifications
    if gemini_client is None:
        raise HTTPException(status_code=503, detail="Client Gemini non disponible")
    
    if not faq:
        raise HTTPException(status_code=503, detail="FAQ non chargée")
    
    try :
        response=answer_faq_question(question_request.question,faq,gemini_client)
            
        return response
    except Exception as e :
        raise HTTPException(status_code=500,detail="Error")

