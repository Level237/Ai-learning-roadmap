# Assistant FAQ PME — V1

API FastAPI d'assistant FAQ utilisant Gemini (`google-genai`) avec sorties structurées Pydantic, gestion explicite de l'incertitude (`needs_human`) et suite de tests automatisés (`pytest`).

## Architecture

- `app/main.py` : routes FastAPI et `lifespan`
- `app/config.py` : configuration (variables d'environnement, modèle, chemins)
- `app/schema.py` : contrats Pydantic (`QuestionRequest`, `FAQResponse` avec validation croisée `needs_human` / `human_reason`)
- `app/retriever.py` : chargement de `data/faq_data.json` et recherche naïve par mots-clés (baseline avant RAG)
- `app/prompts.py` : construction du prompt avec règles de décision
- `app/llm_client.py` : client `google-genai` et sortie JSON forcée
- `app/service.py` : orchestration `retriever -> prompts -> llm_client`
- `tests/units/` : tests unitaires locaux sans appel API
- `tests/eval/` : 20 golden questions paramétrées (`pytest -m eval`)

## Installation et lancement (local)

1. Créer un fichier `.env` à la racine :
   ```env
   GOOGLE_API_KEY=votre_cle_api
   ```
2. Installer les dépendances et lancer le serveur :
   ```bash
   pip install -r requirements.txt
   uvicorn app.main:app --reload
   ```

## Lancement avec Docker

```bash
docker build -t faq-assistant:v1 .
docker run --rm -p 8000:8000 --env-file .env faq-assistant:v1
```

## Exemple d'appel

```bash
curl -X POST [http://127.0.0.1:8000/ask](http://127.0.0.1:8000/ask) \
  -H "Content-Type: application/json" \
  -d '{"question": "Quels sont vos horaires d'\''ouverture ?"}'
```

## Tests

```bash
# Tests unitaires (rapides, sans appel API)
pytest tests/units -v

# Évaluation sur les 20 golden questions (appelle l'API Gemini)
pytest tests/eval -m eval -v
```

## Score baseline V1 (avant RAG)

- **Tests unitaires :** 7/7 passed
- **Golden questions (20 cas) :** 13/18 passed (hors 2 erreurs temporaires `503 UNAVAILABLE` côté serveur Gemini)
  - Formulations exactes, hors périmètre et prompt injections : **13/13**
  - Synonymes, fautes d'orthographe et questions combinées (cas 8 à 12) : **0/5**

## Limitations connues (objectif V2 — RAG)

- La recherche par intersection exacte de mots-clés dans `app/retriever.py` échoue sur les synonymes, les fautes d'orthographe, les termes présents uniquement dans la réponse et les questions combinées (un seul `best_match` renvoyé).
- Pas encore de retry/backoff dédié sur les erreurs `429` / `503` ni d'observabilité (Langfuse prévu en V2 avec `pgvector`).