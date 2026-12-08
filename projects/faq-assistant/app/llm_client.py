from google import genai
import os
from app.schema import FAQResponse
from app.config import Config
def create_gemini_client()->genai.Client:
    
    
    return genai.Client(api_key=Config.GOOGLE_API_KEY)

def generate_faq_response(client:genai.Client,prompt:str)->FAQResponse:
    
    response = client.models.generate_content(
            model=Config.MODEL_NAME,
            contents=prompt,
            config=genai.types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=FAQResponse,
                temperature=Config.TEMPERATURE
            )
        )
    
    return response.parsed