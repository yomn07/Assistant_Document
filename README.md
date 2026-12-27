# Assistant de lecture de documents

Posez une question sur une notice d'appareil en PDF : l'application répond, cite la page source, ou signale que l'information est absente. Elle est pensée pour un technicien de réparation (SAV) qui cherche une valeur précise.

Cette première version (1.1) lit uniquement le texte du PDF. Elle fonctionne en local, sans carte graphique ni compte.

*Projet du module « Système multimodal », II3-IA, 2026/2027.*

## Fonctionnement

1. **Vérifier le fichier :** il doit être un PDF lisible, de 30 Mo et 100 pages au maximum.
2. **Extraire le texte** de chaque page et réparer les caractères mal encodés.
3. **Chercher les 3 pages** les plus proches de la question avec BM25.
4. **Répondre** avec le modèle Qwen2.5 3B, à partir de ces pages seulement.
5. **Contrôler la réponse,** puis l'afficher avec sa page et le temps de calcul.

## Installation

Il faut Python 3.10 ou plus récent et environ 2 Go d'espace pour le modèle, téléchargé depuis Hugging Face à la première utilisation.

**Windows (PowerShell) :**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install https://github.com/abetlen/llama-cpp-python/releases/download/v0.3.38/llama_cpp_python-0.3.38-py3-none-win_amd64.whl
python -m pip install -r requirements.txt
python app.py
```

La troisième commande installe une version déjà compilée de `llama-cpp-python`, ce qui évite d'avoir besoin d'un compilateur C++.

**Linux ou Mac :**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Ouvrez ensuite l'adresse affichée, en général `http://127.0.0.1:7860`. Pour utiliser un modèle GGUF déjà téléchargé, donnez son chemin dans la variable d'environnement `MODEL_PATH`.

## Résultats

Test sur 10 questions qui n'ont pas servi à régler le programme, avec quatre notices, sur un PC sous Windows :

| Emplacement de l'information | Bonnes réponses |
| --- | --- |
| Paragraphe | 4/4 |
| Tableau | 3/4 |
| Absente du document (il faut refuser) | 0/2 |
| **Total** | **7/10** |

La bonne page est parmi les 3 pages lues pour les 8 questions qui ont une réponse. Le temps médian est de 23,7 s par réponse. Avec 10 questions, ces chiffres donnent une tendance, pas une preuve.

## Refaire les tests

Les notices appartiennent à leurs fabricants et ne sont pas incluses dans le dépôt Git. Téléchargez-les et enregistrez-les dans un dossier `data/` (à créer) sous ces noms exacts :

| Nom du fichier | Source |
| --- | --- |
| `lave_vaisselle_TDW4714DSL.pdf` | [Lave-vaisselle Thomson](https://s3fs-sogedis.s3.eu-west-3.amazonaws.com/sogedis_pdf/notice/VEST_52506965_THOMSON_TDW4714DSL.pdf) |
| `seche_linge_CESL7PCWV1.pdf` | [Sèche-linge Continental Edison](https://s3fs-sogedis.s3.eu-west-3.amazonaws.com/sogedis_pdf/notice/VEST_52356704_CONTINENTAL_EDISON_CESL7PCWV1.pdf) |
| `lave_linge_WF814A.pdf` | [Lave-linge Valberg](https://s3fs-sogedis.s3.eu-west-3.amazonaws.com/sogedis_pdf/notice/VEST_52552063_VALBERG_WF814A-20W701T.pdf) |
| `refrigerateur_DP2622IL.pdf` | [Réfrigérateur Far](https://s3fs-sogedis.s3.eu-west-3.amazonaws.com/sogedis_pdf/notice/VEST_52395544_FAR_DP2622IL.pdf) |

```bash
python evaluer.py --questions questions_nouvelles.jsonl --sortie resultats/mes_tests_nouveaux.jsonl
```

Pour tester les garde-fous sans appeler le modèle :

```bash
python -m pip install pytest pypdf
python -m pytest test_garde_fous.py
```

## Garde-fous

- **Fichier :** refusé s'il n'est pas un PDF, est trop gros, est protégé par mot de passe ou ne contient pas de texte.
- **Nombre inconnu :** la réponse est refusée si un de ses nombres n'apparaît dans aucune page lue.
- **Chiffre attendu :** une réponse sans chiffre à une question chiffrée (« Quelle est la durée… ») est refusée.
- **« À vérifier » :** si le modèle déclare l'information absente mais donne une valeur présente dans une page lue, la valeur s'affiche avec cette mention.

## Limites

- L'application répond parfois alors que l'information est absente de la notice. Vérifiez toujours la page citée.
- Un nombre faux peut passer s'il figure ailleurs dans la même page, par exemple dans une colonne voisine.
- Les schémas et les tableaux enregistrés comme des images ne sont pas lus.
- Le score peut changer d'un ordinateur à l'autre, selon la copie du modèle.

## Fichiers

| Fichier | Rôle |
| --- | --- |
| `app.py` | Interface Gradio |
| `rag.py` | Extraction, recherche, appel au modèle et garde-fous |
| `evaluer.py` | Passage des questions et calcul du score |
| `test_garde_fous.py` | Tests des garde-fous |
| `questions_nouvelles.jsonl` | Les 10 questions du test ci-dessus |
| `questions.jsonl` | 10 questions utilisées pour corriger le programme |
| `questions_reglage.jsonl` | 3 questions utilisées pour la mise au point |
| `resultats/` | Réponses enregistrées |

