import pytest
from pydantic import ValidationError
from app.schema import FAQResponse

def test_valid_auto_response():
    
    resp = FAQResponse(
        question =" Quels sont vos horaires ? " ,
        answer = "Lundi au vendredi , 8h-17h",
        confidence = 0.9,
        category = "horaires",
        source = "faq_data.json",
        needs_human=False,
        human_reason=None
    )
    
    assert resp.needs_human is False
    assert resp.human_reason is None
    
def test_valid_human_escalation() :
    
    resp = FAQResponse(
        question ="Comment devenir votre partenaire?",
        answer ="",
        confidence=0.7,
        category="",
        source="",
        needs_human=True,
        human_reason="out_of_scope"
    )
    
    assert resp.needs_human is True
    assert resp.human_reason == "out_of_scope"
    
    
def test_needs_human_without_reason_fails() :
    
    
    with pytest.raises(ValidationError,match="Impossible") as exc_info:
        FAQResponse(
            question ="Comment devenir votre partenaire?",
            answer ="",
            confidence=0.7,
            category="",
            source="",
            needs_human=True,
            human_reason=None
        )

def test_reason_when_no_human_fails():
    
    with pytest.raises(ValidationError) as exc_info:
        
        FAQResponse(
                    question ="Comment devenir votre partenaire?",
                    answer ="",
                    confidence=1.5,
                    category="",
                    source="",
                    needs_human=False,
                    human_reason="missing_info"
                )
    
