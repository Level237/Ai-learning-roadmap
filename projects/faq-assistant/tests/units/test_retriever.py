from app.retriever import find_context
from app.retriever import load_faq
from app.config import Config


FAKE_FAQ = [
    {
        "question": "Quels sont vos horaires d'ouverture ?",
        "answer": "Nous sommes ouverts du lundi au vendredi de 8h à 17h.",
    },
    {
        "question": "Quels moyens de paiement acceptez-vous ?",
        "answer": "Nous acceptons Orange Money, MTN MoMo et espèces.",
    },
]


def test_find_context_match() :
    
    res=find_context(
        "Quels sont vos horaires d'ouverture ?",
        FAKE_FAQ
    )
    
    assert res != "Aucune information trouvée dans la FAQ."
    
    
def test_find_context_no_match() :
    
    res=find_context(
        "météo mars demain",
        FAKE_FAQ
    )
    
    assert  "Aucune information trouvée dans la FAQ." in res
    
    
def test_load_faq_real_file():
    
    faqs=load_faq(Config.FAQ_DATA_PATH)
    
    assert len(faqs)>0