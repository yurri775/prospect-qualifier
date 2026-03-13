"""
ÉTAPE 1 — Créer les collections Qdrant pour la RAG
Lancer UNE SEULE FOIS avant d'ingérer les documents.

Usage : python setup_collections.py
"""

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from dotenv import load_dotenv
import os

load_dotenv()

def main():
    print("\n" + "="*55)
    print("  SETUP QDRANT — Création des collections RAG")
    print("="*55)

    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_key = os.getenv("QDRANT_API_KEY")

    client = QdrantClient(
        url=qdrant_url,
        api_key=qdrant_key or None
    )

    # Vérifie la connexion
    try:
        client.get_collections()
        print(f"\n✅ Connecté à Qdrant : {qdrant_url}")
    except Exception as e:
        print(f"\n❌ Impossible de se connecter à Qdrant : {e}")
        print("   → Vérifie que Docker est lancé : docker compose up -d qdrant")
        return

    # Les 4 collections du système RAG
    collections = {
        "icp_profiles": "Profils de tes clients idéaux (secteur, taille, personas)",
        "product_knowledge": "Tout sur ton produit : features, pricing, cas clients",
        "objections_library": "Objections fréquentes + meilleures réponses",
        "qualification_rules": "Règles BANT personnalisées pour ton business",
    }

    print("\nCréation des collections...\n")

    for name, description in collections.items():
        # Supprime si déjà existante (reset propre)
        try:
            client.delete_collection(name)
            print(f"  🗑️  Ancienne collection '{name}' supprimée")
        except Exception:
            pass

        client.create_collection(
            collection_name=name,
            vectors_config=VectorParams(
                size=384,               # Dimension sentence-transformers MiniLM (gratuit, local)
                distance=Distance.COSINE,
            ),
        )
        print(f"  ✅ '{name}' — {description}")

    print("\n" + "="*55)
    print("  Collections créées avec succès !")
    print("="*55)
    print("\nProchaine étape :")
    print("  → Remplis tes infos dans ingest.py")
    print("  → Lance : python ingest.py")
    print()


if __name__ == "__main__":
    main()
