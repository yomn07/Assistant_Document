"""Tests des garde-fous, sans appel au modèle (il est remplacé par une réponse fixe)."""
import pytest
from pypdf import PdfWriter

import rag

PAGES = [
    "Entretien du filtre à peluches après chaque cycle.",
    "Le tuyau de vidange est installé à 80 cm au maximum.",
    "Le programme coton dure 155 minutes.",
]


def pdf_vide(chemin, mot_de_passe=None):
    w = PdfWriter()
    w.add_blank_page(200, 200)
    if mot_de_passe:
        w.encrypt(mot_de_passe, algorithm="RC4-128")
    w.write(chemin)
    return str(chemin)


def test_refuse_un_faux_pdf(tmp_path):
    f = tmp_path / "image.pdf"
    f.write_bytes(b"\x89PNG\r\n" + b"0" * 100)
    with pytest.raises(rag.FichierInvalide, match="pas un PDF"):
        rag.extraire_pages(str(f))


def test_refuse_un_pdf_sans_texte(tmp_path):
    with pytest.raises(rag.FichierInvalide, match="pas de texte"):
        rag.extraire_pages(pdf_vide(tmp_path / "scan.pdf"))


def test_refuse_un_pdf_protege(tmp_path):
    with pytest.raises(rag.FichierInvalide, match="mot de passe"):
        rag.extraire_pages(pdf_vide(tmp_path / "secret.pdf", "abc"))


@pytest.fixture
def modele(monkeypatch):
    def fixer(reponse, page, trouve=True):
        monkeypatch.setattr(rag, "generer", lambda *_: {"reponse": reponse, "page": page, "trouve": trouve})
    return fixer


def demander(question="Hauteur du tuyau de vidange ?"):
    return rag.repondre(rag.Index(PAGES), question)


def test_accepte_une_reponse_verifiee(modele):
    modele("80 cm au maximum", 2)
    assert demander()["page"] == 2


def test_refuse_quand_le_modele_ne_trouve_pas(modele):
    modele("", 2, trouve=False)
    assert demander()["reponse"] == rag.ABSENT


def test_refuse_un_nombre_invente(modele):
    modele("95 cm au maximum", 2)
    assert demander()["reponse"] == rag.ABSENT


def test_corrige_une_mauvaise_page(modele):
    modele("80 cm au maximum", 42)
    assert demander()["page"] == 2


def test_refuse_une_reponse_sans_lien_avec_les_pages(modele):
    modele("Bluetooth", 2)
    assert demander()["reponse"] == rag.ABSENT


def test_refuse_sans_page_pertinente():
    assert demander("xylophone")["refus"] == "aucune page trouvée"
