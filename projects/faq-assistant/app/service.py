from google import genai
from app.schema import FAQResponse
from app.retriever import retrieve_context
from app.prompts import build_faq_prompt

from app.llm_client import generate_faq_response


def answer_faq_question(question:str,client:genai.client)->FAQResponse :
    
    context = retrieve_context(question, client, top_k=3)
    prompt = build_faq_prompt(context,question)
    
    return generate_faq_response(client,prompt)