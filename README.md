# Assistant de lecture de documents : version 1

L'application répond à une question sur un PDF. Elle cite la page source, ou signale que l'information est absente. Cette version lit uniquement le texte du PDF.

## Lancer l'application

Python 3.10 ou plus récent.

```bash
pip install -r requirements.txt
python app.py
```

Au premier lancement, le modèle Qwen2.5 3B (environ 2 Go) est téléchargé depuis Hugging Face. Pour utiliser un fichier GGUF déjà présent :

```bash
MODEL_PATH=/chemin/modele.gguf python app.py
```

Dans Colab, importez le dossier puis lancez `!pip install -r requirements.txt` et `!GRADIO_SHARE=True python app.py` pour obtenir un lien public temporaire.

## Refaire les tests

```bash
python evaluer.py            # 10 questions, résultats dans resultats/v1_texte.jsonl
pip install pytest pypdf
pytest test_garde_fous.py    # garde-fous, sans appel au modèle
```

`questions_reglage.jsonl` contient 3 questions séparées, utilisées pendant la mise au point. Utilisez-les pour régler les prompts, afin de garder les 10 questions de test neutres.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `rag.py` | Extraction, recherche BM25, appel au modèle, garde-fous |
| `app.py` | Interface Gradio et temps de réponse |
| `evaluer.py` | Passage du jeu de test et notation |
| `questions.jsonl` | 10 questions, réponses attendues et pages (numéros de page du PDF) |
| `resultats/` | Réponses enregistrées |
| `data/` | Les deux notices de test |

## Garde-fous

1. Le fichier est refusé s'il n'est pas un PDF, dépasse 30 Mo ou 100 pages, est protégé par mot de passe ou ne contient pas de texte.
2. La réponse est refusée si le modèle ne trouve pas l'information, ou si un nombre de la réponse n'existe dans aucune page lue.

Limite connue : le garde-fou 2 laisse passer un nombre faux s'il figure ailleurs dans la même page, par exemple dans la colonne voisine d'un tableau.

## Sources des notices

Documents de leurs fabricants, utilisés pour un travail d'étude. Ne les republiez pas sans vérifier leurs droits ; donnez plutôt les liens.

- [Lave-vaisselle Thomson TDW4714DSL](https://s3fs-sogedis.s3.eu-west-3.amazonaws.com/sogedis_pdf/notice/VEST_52506965_THOMSON_TDW4714DSL.pdf)
- [Sèche-linge Continental Edison CESL7PCWV1](https://s3fs-sogedis.s3.eu-west-3.amazonaws.com/sogedis_pdf/notice/VEST_52356704_CONTINENTAL_EDISON_CESL7PCWV1.pdf)
