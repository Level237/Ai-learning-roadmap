from dotenv import load_dotenv
from google import genai
import os
from pathlib import Path

load_dotenv()

class Config():
    
    
    GOOGLE_API_KEY : str = os.getenv("GOOGLE_API_KEY")
    CLIENT = genai.Client(api_key=GOOGLE_API_KEY)
    MODEL_NAME : str = "gemini-2.5-flash"
    TEMPERATURE : float = 0.2
    FAQ_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "faq_data.json"
    
