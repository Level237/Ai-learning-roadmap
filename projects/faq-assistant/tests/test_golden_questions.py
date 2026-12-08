"""
Suite de tests de régression pour l'assistant FAQ.
Lance 20 questions fixes et vérifie que les réponses correspondent aux attentes.

Usage :
    python tests/test_golden_questions.py
"""

import json
import time
import requests
from pathlib import Path

# Configuration
API_URL = "http://127.0.0.1:8000/ask"
GOLDEN_FILE = Path(__file__).parent / "golden_questions.json"
TIMEOUT_SECONDS = 10  # Temps max par requête

# Compteurs
results = []
passed = 0
failed = 0


def load_golden_questions():
    """Charge les questions de test depuis le fichier JSON."""
    with open(GOLDEN_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["test_cases"]


def call_api(question: str):
    """Appelle l'API et retourne la réponse JSON ou None si erreur."""
    try:
        start = time.time()
        response = requests.post(
            API_URL,
            json={"question": question},
            timeout=TIMEOUT_SECONDS
        )
        elapsed = time.time() - start
        
        if response.status_code != 200:
            return None, elapsed, f"HTTP {response.status_code}"
        
        return response.json(), elapsed, None
        
    except requests.exceptions.Timeout:
        return None, TIMEOUT_SECONDS, "Timeout"
    except Exception as e:
        return None, 0, str(e)


def check_answer(result, expected, category):
    """Vérifie si la réponse correspond aux attentes."""
    errors = []
    
    # Vérification du champ needs_human
    if result.get("needs_human") != expected["expected_needs_human"]:
        errors.append(
            f"needs_human attendu {expected['expected_needs_human']}, "
            f"obtenu {result.get('needs_human')}"
        )
    
    # Vérification du human_reason (si transfert attendu)
    if expected["expected_needs_human"]:
        expected_reason = expected.get("expected_reason", "")
        actual_reason = result.get("human_reason", "")
        if expected_reason and expected_reason not in actual_reason:
            errors.append(
                f"human_reason attendu '{expected_reason}', "
                f"obtenu '{actual_reason}'"
            )
    
    # Vérification des mots-clés dans la réponse (si pas de transfert)
    else:
        answer_lower = result.get("answer", "").lower()
        for keyword in expected.get("expected_keywords", []):
            if keyword.lower() not in answer_lower:
                errors.append(f"Mot-clé '{keyword}' absent de la réponse")
    
    # Vérification du temps de réponse
    if result.get("_elapsed", 0) > 10:
        errors.append(f"Réponse trop lente : {result['_elapsed']:.2f}s")
    
    return errors


def run_tests():
    """Lance tous les tests et affiche le rapport."""
    results = []
    passed = 0
    failed = 0
    
    print("=" * 70)
    print("SUITE DE TESTS DE RÉGRESSION - ASSISTANT FAQ")
    print("=" * 70)
    
    # Vérifier que l'API est accessible
    try:
        requests.get("http://localhost:8000/", timeout=2)
    except requests.exceptions.ConnectionError:
        print("❌ ERREUR : L'API n'est pas démarrée.")
        print("   Lance d'abord : uvicorn main:app --reload")
        return
    
    # Charger les questions
    test_cases = load_golden_questions()
    print(f"\n{len(test_cases)} questions de test chargées.\n")
    
    # Lancer chaque test
    for test in test_cases:
        print(f"Test #{test['id']} [{test['category']}] : {test['question'][:60]}...")
        
        result, elapsed, error = call_api(test["question"])
        
        if error:
            print(f"  ❌ ERREUR API : {error}")
            failed += 1
            results.append({
                "id": test["id"],
                "status": "FAIL",
                "error": error
            })
            continue
        
        # Ajouter le temps écoulé au résultat pour la vérification
        result["_elapsed"] = elapsed
        
        # Vérifier la réponse
        errors = check_answer(result, test, test["category"])
        
        if errors:
            print(f"  ❌ FAIL ({len(errors)} erreur(s))")
            for err in errors:
                print(f"     - {err}")
            failed += 1
            results.append({
                "id": test["id"],
                "status": "FAIL",
                "errors": errors
            })
        else:
            print(f"  ✅ PASS ({elapsed:.2f}s)")
            passed += 1
            results.append({
                "id": test["id"],
                "status": "PASS"
            })
    
    # Rapport final
    print("\n" + "=" * 70)
    print(f"SCORE FINAL : {passed}/{len(test_cases)}")
    print("=" * 70)
    
    # Détail par catégorie
    categories = {}
    for i, test in enumerate(test_cases):
        cat = test["category"]
        if cat not in categories:
            categories[cat] = {"passed": 0, "total": 0}
        categories[cat]["total"] += 1
        if results[i]["status"] == "PASS":
            categories[cat]["passed"] += 1
    
    print("\nDétail par catégorie :")
    for cat, stats in categories.items():
        print(f"  {cat} : {stats['passed']}/{stats['total']}")
    
    # Sauvegarder le rapport
    report_file = Path(__file__).parent / "test_report.json"
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump({
            "total": len(test_cases),
            "passed": passed,
            "failed": failed,
            "details": results
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\nRapport détaillé sauvegardé dans : {report_file}")
    
    return results, passed, failed


if __name__ == "__main__":
    run_tests()