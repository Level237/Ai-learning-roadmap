from google import genai
from app.schema import FAQResponse
from app.retriever import find_context
from app.prompts import build_faq_prompt

from app.llm_client import generate_faq_response
def answer_faq_question(question:str,faq:list[dict],client:genai.client)->FAQResponse :
    context = find_context(question,faq)
    prompt = build_faq_prompt(context,question)
    
    return generate_faq_response(client,prompt)