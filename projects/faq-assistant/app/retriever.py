from pathlib import Path
from app.config import Config
import json

def load_faq(path:Path)->list[dict]:
    
    with open(path,'r',encoding="utf-8") as f:
        
        return json.load(f)
    
def find_context(question,faq):
    
    question_lower = question.lower()
    best_match = None
    best_score = 0
    context = ""
    for item in faq:
            # Compter les mots en commun
        item_words = set(item["question"].lower().split())
        question_words = set(question_lower.split())
        score = len(item_words & question_words)
            
        if score > best_score:
            best_score = score
            best_match = item
        
        # Si aucun match trouvé, on donne un contexte vide
    if best_match is None or best_score == 0:
        context = "Aucune information trouvée dans la FAQ."
    else:
        context = f"Question de référence : {best_match['question']}\nRéponse : {best_match['answer']}"
        
    return context