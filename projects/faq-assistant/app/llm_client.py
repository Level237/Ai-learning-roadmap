from google import genai
from google.genai import types,errors
import os
from app.schema import FAQResponse
from app.config import Config

import time



class LLMUnavailableError(Exception):
    
    def __init__(self,model_name:str,message="Service LLM indisponible"):
        self.model_name = model_name
        self.message =message
        
        self.message = f"{message} (modèle : {model_name})"
        
        super().__init__(self.message)
    
def create_gemini_client()->genai.Client:
    
    
    return genai.Client(api_key=Config.GOOGLE_API_KEY)

def generate_faq_response(client:genai.Client,prompt:str,max_retries:int = 3)->FAQResponse :
    
    last_error: Exception | None = None
    
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=Config.MODEL_NAME,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=FAQResponse,
                    temperature=Config.TEMPERATURE,
                ),
            )
            return response.parsed
        except errors.APIError as e:
            # On ne réessaie que sur les erreurs temporaires (quota 429 ou pic de charge 503)
            if e.code in (429, 503) and attempt < max_retries - 1:
                wait_seconds = 5 * (attempt + 1)
                print(f"Gemini {e.code} (tentative {attempt + 1}/{max_retries}), pause {wait_seconds}s...")
                time.sleep(wait_seconds)
                last_error = e
                continue
            raise LLMUnavailableError(str(e)) from e

    raise LLMUnavailableError(str(last_error))


def embed_text(client:genai.Client,text:str)->list[float]:
    
    response = client.models.embed_content(
        model=Config.EMBEDDING_MODEL,
        contents=text,
        # Force 768 dimensions pour correspondre exactement à VECTOR(768) dans db/init.sql
        config = types.EmbedContentConfig(output_dimensionality=Config.EMBEDDING_DIM)
    )
    
    # response.embeddings est une liste (1 élément par texte envoyé) ; .values donne la list[float]
    return response.embeddings[0].values