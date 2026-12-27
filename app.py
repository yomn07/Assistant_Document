"""Interface Gradio de la version 1.1 (texte seul)."""
from functools import lru_cache

import gradio as gr

import rag


@lru_cache(maxsize=8)
def indexer(chemin):
    return rag.Index(rag.extraire_pages(chemin))


def poser(fichier, question):
    if not fichier:
        return "Ajoutez d'abord un PDF.", ""
    if not question or not question.strip():
        return "Écrivez une question.", ""
    try:
        index = indexer(fichier)
    except rag.FichierInvalide as e:
        return f"Fichier refusé : {e}", ""
    r = rag.repondre(index, question.strip())
    alerte = "À vérifier : le modèle n'est pas sûr de cette réponse.\n\n" if r["a_verifier"] else ""
    source = f"\n\nSource : page {r['page']} du PDF" if r["page"] else ""
    details = (
        f"Pages lues : {', '.join(map(str, r['pages_lues'])) or 'aucune'}\n"
        f"Recherche : {r['temps_recherche_s'] * 1000:.1f} ms\n"
        f"Génération : {r['temps_generation_s']:.1f} s"
    )
    if r["refus"]:
        details += f"\nMotif du refus : {r['refus']}"
    return alerte + r["reponse"] + source, details


demo = gr.Interface(
    fn=poser,
    inputs=[
        gr.File(label="Document PDF", type="filepath"),
        gr.Textbox(label="Question", placeholder="Quelle est la durée du programme Éco ?"),
    ],
    outputs=[gr.Textbox(label="Réponse", lines=4), gr.Textbox(label="Détails et temps de réponse", lines=4)],
    title="Assistant de lecture de documents",
    description="Version 1.1 : le PDF est lu comme du texte. La réponse cite sa page, ou signale que l'information est absente.",
    submit_btn="Demander",
    clear_btn="Effacer",
    flagging_mode="never",
)

if __name__ == "__main__":
    demo.launch()
