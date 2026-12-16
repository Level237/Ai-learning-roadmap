import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.schema import FAQResponse
import time

GOLDEN_PATH = Path(__file__).parent / "golden_questions.json"

def load_cases():
    return json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))['test_cases']

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c

@pytest.mark.eval
@pytest.mark.parametrize("case", load_cases(), ids=lambda c: c.get("id", c["question"][:30]))
def test_golden_question(client, case):
    # 1. Appelle client.post("/ask", json={"question": case["question"]})
    
    try :
        res= client.post("/ask", json={"question": case["question"]})
        
        
        
    # 2. Vérifie status_code == 200
        assert res.status_code == 200,res.text
    # 3. Valide le schéma avec FAQResponse.model_validate(response.json())
    
        data = FAQResponse.model_validate(res.json())
    # 4. Vérifie needs_human, human_reason et les mots-clés attendus dans answer

        if not case["expected_needs_human"]:
                assert ".md" in data.source
        assert data.needs_human is case["expected_needs_human"]
        assert data.human_reason == case["expected_human_reason"]
        
        for kw in case.get("expected_keywords",[]):
            assert kw.lower() in data.answer.lower()
            
    finally:
        time.sleep(4)

    
    
    