"""
scripts/construire_vectorstore.py

Script CLI d'ingestion persistante du corpus documentaire vers ChromaDB.
Réutilise exclusivement app.services.vectorstore_service (NON MODIFIÉ).

Deux étapes strictement séparées :
  1. Audit -- lecture disque uniquement, AUCUN appel Gemini, AUCUNE
     écriture ChromaDB. Compare le corpus réel à CLIENT_SOURCE_FILES,
     signale fichiers manquants/casse/orphelins, calcule les chunks qui
     seraient produits.
  2. Construction -- appelle construire_vectorstore() (Gemini + ChromaDB
     réels), UNIQUEMENT après confirmation explicite (interactive ou
     --oui) suite à l'audit.

Usage :
    python scripts/construire_vectorstore.py --sources ./sources --persistence ./data/vectorstore
    python scripts/construire_vectorstore.py --sources ./sources --persistence ./data/vectorstore --construire
    python scripts/construire_vectorstore.py --sources ./sources --persistence ./data/vectorstore --construire --oui

Aucun chemin n'est codé en dur -- --sources/--persistence sont
obligatoires, jamais de valeur par défaut supposée.
"""

import argparse
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path

from app.services.vectorstore_service import (
    CLIENT_SOURCE_FILES,
    construire_chunks,
    construire_vectorstore,
    embed_texts_gemini,
)


@dataclass
class RapportAudit:
    dossier_existe: bool
    fichiers_manquants: list[str] = field(default_factory=list)
    problemes_de_casse: list[tuple[str, str]] = field(default_factory=list)
    fichiers_orphelins: list[str] = field(default_factory=list)
    chunks_par_client: dict[str, int] = field(default_factory=dict)
    skill_md_present: bool = False

    @property
    def sans_probleme_bloquant(self) -> bool:
        return self.dossier_existe and not self.fichiers_manquants and not self.problemes_de_casse


def _noms_attendus() -> dict[str, str]:
    """Mappe nom_fichier_attendu (casse exacte, cf. CLIENT_SOURCE_FILES) -> client."""
    noms: dict[str, str] = {}
    for client, fichiers in CLIENT_SOURCE_FILES.items():
        if fichiers.get("docx"):
            noms[fichiers["docx"]] = client
        if fichiers.get("toki"):
            noms[fichiers["toki"]] = client
    return noms


def auditer_corpus(dossier_sources: Path) -> RapportAudit:
    """
    Audit PUR -- aucun appel réseau, aucune écriture. Lecture disque
    uniquement (iterdir/exists + construire_chunks, qui ne fait que lire
    des fichiers texte -- vérifié sur le contenu réel de
    vectorstore_service.py, aucun appel embed_fn dans construire_chunks).
    """
    if not dossier_sources.exists():
        return RapportAudit(dossier_existe=False)

    fichiers_reels = [f.name for f in dossier_sources.iterdir() if f.is_file()]
    fichiers_reels_lower = {f.lower(): f for f in fichiers_reels}
    noms_attendus = _noms_attendus()

    fichiers_manquants: list[str] = []
    problemes_de_casse: list[tuple[str, str]] = []

    for nom_attendu, _client in noms_attendus.items():
        if nom_attendu in fichiers_reels:
            continue
        trouve_insensible = fichiers_reels_lower.get(nom_attendu.lower())
        if trouve_insensible:
            problemes_de_casse.append((nom_attendu, trouve_insensible))
        else:
            fichiers_manquants.append(nom_attendu)

    noms_attendus_lower = {n.lower() for n in noms_attendus}
    fichiers_orphelins = [
        f for f in fichiers_reels
        if f.lower() not in noms_attendus_lower and f.lower() != "skill.md"
    ]

    skill_md_present = "SKILL.md" in fichiers_reels

    chunks = construire_chunks(dossier_sources)
    chunks_par_client: dict[str, int] = {}
    for c in chunks:
        chunks_par_client[c.client] = chunks_par_client.get(c.client, 0) + 1

    return RapportAudit(
        dossier_existe=True,
        fichiers_manquants=fichiers_manquants,
        problemes_de_casse=problemes_de_casse,
        fichiers_orphelins=fichiers_orphelins,
        chunks_par_client=chunks_par_client,
        skill_md_present=skill_md_present,
    )


def formater_rapport(rapport: RapportAudit) -> str:
    lignes = []
    if not rapport.dossier_existe:
        lignes.append("❌ Le dossier source n'existe pas.")
        return "\n".join(lignes)

    lignes.append(f"SKILL.md présent : {'oui' if rapport.skill_md_present else 'non (optionnel)'}")

    if rapport.fichiers_manquants:
        lignes.append(f"⚠️ Fichiers manquants ({len(rapport.fichiers_manquants)}) :")
        for f in rapport.fichiers_manquants:
            lignes.append(f"   - {f}")
    else:
        lignes.append("✓ Aucun fichier manquant.")

    if rapport.problemes_de_casse:
        lignes.append(f"⚠️ Problèmes de casse ({len(rapport.problemes_de_casse)}) :")
        for attendu, trouve in rapport.problemes_de_casse:
            lignes.append(f"   - attendu {attendu!r}, trouvé {trouve!r}")
    else:
        lignes.append("✓ Aucun problème de casse.")

    if rapport.fichiers_orphelins:
        lignes.append(f"ℹ️ Fichiers orphelins/non référencés ({len(rapport.fichiers_orphelins)}) :")
        for f in rapport.fichiers_orphelins:
            lignes.append(f"   - {f}")

    if rapport.chunks_par_client:
        lignes.append("📄 Chunks qui seraient construits, par client :")
        for client, n in sorted(rapport.chunks_par_client.items()):
            lignes.append(f"   - {client} : {n} chunk(s)")
    else:
        lignes.append("⚠️ Aucun chunk ne serait produit (corpus vide ou entièrement non reconnu).")

    return "\n".join(lignes)


def verifier_cle_gemini_presente() -> None:
    """Vérifie uniquement la PRÉSENCE de GEMINI_API_KEY -- ne logge/affiche jamais sa valeur."""
    if not os.getenv("GEMINI_API_KEY"):
        raise ValueError(
            "GEMINI_API_KEY manquante ou vide -- vérifie ton fichier .env avant de lancer la construction."
        )


def main():
    parser = argparse.ArgumentParser(description="Ingestion persistante du corpus documentaire vers ChromaDB.")
    parser.add_argument("--sources", type=Path, required=True, help="Dossier contenant SKILL.md/.docx/TOKI_*.txt")
    parser.add_argument("--persistence", type=Path, required=True, help="Dossier de sortie du vectorstore ChromaDB")
    parser.add_argument("--construire", action="store_true", help="Lance la construction réelle (Gemini + ChromaDB) après l'audit")
    parser.add_argument("--oui", action="store_true", help="Confirme la construction sans invite interactive (usage scripté)")
    args = parser.parse_args()

    print(f"=== AUDIT : {args.sources} ===")
    rapport = auditer_corpus(args.sources)
    print(formater_rapport(rapport))

    if not args.construire:
        print("\nAudit terminé. Relance avec --construire pour lancer la construction réelle (coûts API Gemini).")
        return

    if not rapport.dossier_existe:
        print("\n❌ Construction annulée : dossier source introuvable.")
        sys.exit(1)

    if not args.oui:
        reponse = input("\nConfirmer la construction réelle (appels Gemini, écriture ChromaDB) ? [oui/NON] : ")
        if reponse.strip().lower() not in ("oui", "o", "yes", "y"):
            print("Construction annulée.")
            return

    verifier_cle_gemini_presente()

    print(f"\n=== CONSTRUCTION : {args.persistence} (embeddings Gemini) ===")
    construire_vectorstore(args.sources, args.persistence, embed_fn=embed_texts_gemini)
    print("✅ Vectorstore construit avec succès.")


if __name__ == "__main__":
    main()