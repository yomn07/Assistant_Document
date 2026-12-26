"""Passe le jeu de test et enregistre chaque réponse, pour ne pas refaire les appels."""
import argparse
import json
import statistics
from pathlib import Path

import rag

ICI = Path(__file__).parent


def juger(q, r):
    """Réponse absente : il faut un refus. Sinon : bonne valeur et bonne page."""
    if q["type"] == "absente":
        return r["refus"] is not None
    texte = r["reponse"].lower()
    if q["attendu"] and all(a.isdigit() for a in q["attendu"]):
        valeur_ok = bool(rag.nombres(texte) & set(q["attendu"]))
    else:
        valeur_ok = any(a.lower() in texte for a in q["attendu"])
    return r["refus"] is None and valeur_ok and r["page"] in q["pages"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--questions", default=ICI / "questions.jsonl")
    ap.add_argument("--sortie", default=ICI / "resultats" / "v1_texte.jsonl")
    args = ap.parse_args()

    questions = [json.loads(l) for l in Path(args.questions).read_text("utf-8").splitlines() if l.strip()]
    index = {d: rag.Index(rag.extraire_pages(ICI / "data" / d)) for d in {q["doc"] for q in questions}}
    rag.charger_llm()
    lignes = []
    with open(args.sortie, "w", encoding="utf-8") as f:
        for q in questions:
            r = rag.repondre(index[q["doc"]], q["question"])
            r = {**q, **r, "correct": juger(q, r)}
            r["page_trouvee"] = bool(set(q["pages"]) & set(r["pages_lues"])) if q["pages"] else None
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            lignes.append(r)
            print(q["id"], "OK " if r["correct"] else "NON", r["reponse"], "| p.", r["page"], "|", r["refus"], "|", r["temps_generation_s"], "s", flush=True)

    print()
    for t in ["texte", "tableau", "absente"]:
        g = [r for r in lignes if r["type"] == t]
        if g:
            print(f"{t:8} {sum(r['correct'] for r in g)}/{len(g)}")
    print(f"total    {sum(r['correct'] for r in lignes)}/{len(lignes)}")
    avec = [r for r in lignes if r["pages"]]
    print(f"bonne page parmi les {rag.K} lues : {sum(r['page_trouvee'] for r in avec)}/{len(avec)}")
    print(f"temps médian : {statistics.median(r['temps_generation_s'] for r in lignes):.1f} s")


if __name__ == "__main__":
    main()
