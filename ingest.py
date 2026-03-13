"""
ÉTAPE 2 — Ingestion des documents dans la base RAG (Qdrant)

GRATUIT : utilise sentence-transformers en local (pas d'API payante).

INSTRUCTIONS :
  1. Lance d'abord le service d'embedding : python embed_service/main.py
  2. Remplis les sections marquées ── TON CONTENU ──
  3. Lance : python ingest.py

Pour ajouter des PDFs : utilise ingest_pdf(chemin, collection)
"""

from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, Distance, VectorParams
from dotenv import load_dotenv
import os, uuid, requests
from pathlib import Path

try:
    import PyPDF2
    PDF_SUPPORTED = True
except ImportError:
    PDF_SUPPORTED = False

load_dotenv()

# ─── Connexions ────────────────────────────────────────────────────────────────
qdrant = QdrantClient(
    url=os.getenv("QDRANT_URL", "http://localhost:6333"),
    api_key=os.getenv("QDRANT_API_KEY") or None,
)

EMBED_URL = os.getenv("EMBED_SERVICE_URL", "http://localhost:8000/embed")


# ─── Fonctions utilitaires ─────────────────────────────────────────────────────

def embed(text: str) -> list[float]:
    """
    Appelle le service d'embedding local (sentence-transformers).
    GRATUIT — tourne sur ta machine, aucune API.
    Assure-toi que embed_service/main.py est lancé.
    """
    try:
        r = requests.post(EMBED_URL, json={"text": text.strip()}, timeout=10)
        r.raise_for_status()
        return r.json()["embedding"]
    except requests.exceptions.ConnectionError:
        raise ConnectionError(
            "❌ Service d'embedding non accessible.\n"
            "   → Lance dans un autre terminal : python embed_service/main.py"
        )


def ingest_document(collection: str, content: str, metadata: dict = {}):
    """Ingère un document dans Qdrant."""
    vector = embed(content)
    point  = PointStruct(
        id=str(uuid.uuid4()),
        vector=vector,
        payload={"content": content, **metadata},
    )
    qdrant.upsert(collection_name=collection, points=[point])
    preview = content.strip().replace("\n", " ")[:70]
    print(f"    ✅ {preview}...")


def ingest_pdf(pdf_path: str, collection: str, metadata: dict = {}):
    """Ingère un PDF page par page."""
    if not PDF_SUPPORTED:
        print("  ⚠️  PyPDF2 non installé — pip install pypdf2")
        return
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for i, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and len(text.strip()) > 50:
                ingest_document(
                    collection, text,
                    {**metadata, "source": Path(pdf_path).name, "page": i + 1},
                )
    print(f"  📄 PDF ingéré : {pdf_path} ({len(reader.pages)} pages)")


# ══════════════════════════════════════════════════════════════════════════════
#   ── SECTION À PERSONNALISER ──
#   Remplis avec tes vraies infos business ci-dessous
# ══════════════════════════════════════════════════════════════════════════════

def ingest_icp_profiles():
    print("\n📂 Ingestion des profils ICP...")
    profiles = [
        {
            "content": """
            ICP Tier 1 — Client idéal prioritaire.
            Secteur : SaaS B2B, Tech, FinTech, Scale-up.
            Taille entreprise : 20 à 200 employés.
            Décideur principal : CEO, CTO, VP Sales ou Head of Revenue.
            Budget logiciels annuel : 20 000€ à 150 000€ par an.
            Problème clé : l'équipe commerciale passe plus de 50% de son temps
            à traiter des leads non qualifiés. Le taux de transformation lead-to-deal
            est inférieur à 5%. Les commerciaux sont frustrés.
            Objectif : automatiser la qualification pour multiplier par 3 le nombre
            de deals traités par commercial.
            Signal d'achat fort : recrutement de commerciaux en cours,
            objectif de croissance ARR affiché, levée de fonds récente.
            Timeline d'achat typique : décision en moins de 30 jours quand urgent.
            Valeur perçue : gain de temps immédiat, ROI mesurable en 60 jours.
            """,
            "tier": 1, "priority": "high",
        },
        {
            "content": """
            ICP Tier 2 — Client secondaire intéressant.
            Secteur : Agences marketing, cabinets de conseil B2B, services professionnels.
            Taille entreprise : 5 à 50 employés.
            Décideur principal : Fondateur, Directeur commercial, ou Partner.
            Budget : 5 000€ à 30 000€ par an.
            Problème clé : gestion des prospects 100% manuelle par email et tableur.
            Pas de processus de qualification défini. Chaque commercial a sa propre méthode.
            Objectif : structurer et accélérer le process commercial pour passer à l'échelle.
            Timeline : plus flexible, décide en 1 à 3 mois.
            Signal d'achat : premier commercial recruté, ou volonté de doubler le CA cette année.
            """,
            "tier": 2, "priority": "medium",
        },
        {
            "content": """
            Profil hors cible — À disqualifier immédiatement.
            Taille : moins de 5 employés sans équipe commerciale,
            ou grandes entreprises avec processus appels d'offres.
            Secteur : e-commerce B2C pur, associations, secteur public, ONG.
            Signaux négatifs clairs : pas d'équipe commerciale du tout,
            cherche uniquement à comparer les prix, budget inférieur à 3 000€,
            pas de décideur identifié, projet dans 1 an minimum,
            demande de devis sans aucune information sur leur situation.
            Action recommandée : marquer DISQUALIFIED, ne pas engager de ressources commerciales.
            """,
            "tier": 0, "priority": "disqualify",
        },
    ]
    for p in profiles:
        ingest_document("icp_profiles", p["content"], {"tier": p["tier"], "priority": p["priority"]})


def ingest_product_knowledge():
    print("\n📂 Ingestion de la connaissance produit...")
    docs = [
        {
            "content": """
            Produit : [NOM DE TON SAAS / SERVICE]
            Catégorie : Outil d'automatisation de qualification commerciale B2B par IA.

            Ce qu'on résout :
            Les équipes commerciales perdent 60% de leur temps sur des leads froids.
            Notre solution qualifie automatiquement chaque prospect entrant en moins de
            2 minutes selon la méthode BANT, sur tous les canaux.

            Fonctionnalités principales :
            - Qualification automatique BANT par IA (Groq + Llama 3.3)
            - Score de 0 à 100 avec explication détaillée pour chaque critère
            - Capture multi-canal : formulaire web, email, WhatsApp, CRM
            - Synchronisation bidirectionnelle avec HubSpot
            - Alertes temps réel sur Slack pour les leads HOT (score > 70)
            - Base de connaissance RAG personnalisable

            Résultats clients typiques :
            - 3x plus de deals traités par commercial
            - Réduction 40% du cycle de vente moyen
            - ROI positif dès le 2ème mois
            - Mise en production en 48h
            """,
            "type": "overview",
        },
        {
            "content": """
            Tarifs [NOM DE TON SAAS] :

            Plan Starter — 299€ HT / mois
            - Jusqu'à 500 prospects qualifiés par mois
            - 2 canaux d'entrée (formulaire web + email)
            - Intégration HubSpot incluse
            - Support email

            Plan Growth — 799€ HT / mois
            - Jusqu'à 2 000 prospects qualifiés par mois
            - Tous les canaux (web, email, WhatsApp, CRM)
            - Dashboard analytics avancé
            - Onboarding dédié (2h offert)

            Plan Scale — Sur devis (à partir de 2 000€ HT / mois)
            - Volume illimité, SLA 99.9%, Account Manager dédié

            Essai gratuit : 14 jours, accès complet, sans carte bancaire.
            Engagement annuel : -20% sur tous les plans.
            """,
            "type": "pricing",
        },
        {
            "content": """
            Cas clients et résultats :

            Cas 1 — Agence marketing (35 personnes)
            Avant : triage manuel 4h/jour sur 250 leads/mois.
            Après : 0h de triage, commercial traite 45 vrais leads qualifiés.
            Résultat : taux de close 8% → 31%. ROI semaine 3.

            Cas 2 — SaaS RH (60 personnes, Series A)
            Avant : 400 leads/mois, 85% hors-cible, équipe submergée.
            Après : score BANT automatique sur 100% des leads.
            Résultat : cycle de vente 45j → 28j, CAC -34%.

            Intégrations disponibles :
            HubSpot, Salesforce, Pipedrive, Slack, Gmail, Outlook,
            WhatsApp Business, Typeform, Tally, Intercom.
            """,
            "type": "case_studies",
        },
    ]
    for d in docs:
        ingest_document("product_knowledge", d["content"], {"type": d["type"]})


def ingest_objections():
    print("\n📂 Ingestion des objections & réponses...")
    objections = [
        {
            "content": """
            Objection : C'est trop cher / pas de budget
            Signal BANT : Budget faible (0-10/25).
            Réponse : Comprendre le budget disponible.
            "Quel est votre budget pour des outils commerciaux ?"
            Argument ROI : 1 deal supplémentaire couvre l'abonnement Starter.
            Si pas de budget : COLD, envoyer case study ROI, recontacter dans 60 jours.
            """,
            "type": "price",
        },
        {
            "content": """
            Objection : Je dois en parler à mon responsable / je ne décide pas
            Signal BANT : Authority faible (5-10/25).
            Réponse : Identifier le vrai décideur.
            "Qui sera impliqué dans cette décision ?"
            Proposer une présentation adaptée au décideur.
            Demander un appel avec le décideur présent.
            Ne pas investir avant d'avoir accès au DM.
            """,
            "type": "authority",
        },
        {
            "content": """
            Objection : On gère avec Excel / on a déjà un processus / pas besoin
            Signal BANT : Need faible (5-10/25).
            Réponse : Quantifier le coût du process actuel.
            "Combien de leads par mois ? Combien de temps à les trier ?"
            Si > 100 leads/mois : démontrer le gain de temps.
            Si < 30 leads/mois : COLD, recontacter quand ils scalent.
            """,
            "type": "need",
        },
        {
            "content": """
            Objection : Pas maintenant / l'année prochaine / pas notre priorité
            Signal BANT : Timeline longue (0-10/25).
            Réponse : Comprendre la vraie raison.
            "Qu'est-ce qui changerait pour vous d'ici là ?"
            Si budgétaire : proposer une proposition formelle pour le prochain cycle.
            Si priorité : séquence nurturing 90 jours.
            Timeline > 6 mois → COLD. 3-6 mois → WARM.
            """,
            "type": "timeline",
        },
        {
            "content": """
            Objection : On a déjà un outil similaire / vous avez un concurrent
            Signal BANT : Need partiellement couvert.
            Réponse : Identifier les gaps de leur outil actuel.
            "Qu'est-ce qui vous frustre dans votre outil actuel ?"
            Ne jamais critiquer le concurrent.
            Proposer une démo ciblée sur les lacunes identifiées.
            Si satisfait de leur outil : COLD, garder la relation.
            """,
            "type": "competitor",
        },
    ]
    for o in objections:
        ingest_document("objections_library", o["content"], {"type": o["type"]})


def ingest_qualification_rules():
    print("\n📂 Ingestion des règles BANT...")
    rules = [
        {
            "content": """
            Grille de scoring BANT :

            BUDGET (0-25) :
            25=budget confirmé et aligné | 20=contexte très favorable | 15=probable
            10=incertain | 5=contrainte forte | 0=pas de budget

            AUTHORITY (0-25) :
            25=CEO/Fondateur/VP/CTO décideur final | 20=Directeur avec signature
            15=Manager forte influence | 10=Commercial senior | 5=Opérationnel | 0=inconnu

            NEED (0-25) :
            25=douleur urgente quantifiée | 20=besoin clair actif | 15=besoin reconnu
            10=curiosité benchmark | 5=besoin vague | 0=pas de besoin

            TIMELINE (0-25) :
            25=<2 semaines | 20=dans le mois | 15=ce trimestre (1-3 mois)
            10=3-6 mois | 5=>6 mois | 0=pas de projet
            """,
            "type": "scoring_matrix",
        },
        {
            "content": """
            Décisions et actions automatiques :

            HOT (70-100) : Alerte Slack immédiate + tâche HubSpot "Appeler dans 2h" + Deal créé.
            WARM (40-69) : Séquence email nurturing 5 emails sur 3 semaines. Tag "warm-bant".
            COLD (20-39) : Séquence nurturing 60-90 jours. Pas d'action commerciale directe.
                           Réactivation si visite page pricing ou ouverture de 3 emails.
            DISQUALIFIED (0-19) : Archivage avec raison. Aucun email commercial.
                                   Conservation 6 mois pour retargeting futur.
            """,
            "type": "decision_rules",
        },
    ]
    for r in rules:
        ingest_document("qualification_rules", r["content"], {"type": r["type"]})


# ══════════════════════════════════════════════════════════════════════════════
def main():
    print("\n" + "="*55)
    print("  INGESTION RAG — Chargement des documents")
    print("="*55)

    # Vérifie Qdrant
    try:
        cols = [c.name for c in qdrant.get_collections().collections]
        required = ["icp_profiles", "product_knowledge", "objections_library", "qualification_rules"]
        missing = [r for r in required if r not in cols]
        if missing:
            print(f"\n❌ Collections manquantes : {missing}")
            print("   → Lance d'abord : python setup_collections.py")
            return
        print(f"\n✅ Qdrant OK")
    except Exception as e:
        print(f"\n❌ Qdrant inaccessible : {e}")
        print("   → Lance : docker compose up -d qdrant")
        return

    # Vérifie le service d'embedding
    try:
        r = requests.post(EMBED_URL, json={"text": "test"}, timeout=5)
        r.raise_for_status()
        dim = len(r.json()["embedding"])
        print(f"✅ Embed Service OK (dim={dim})")
    except Exception:
        print(f"\n❌ Embed Service inaccessible sur {EMBED_URL}")
        print("   → Ouvre un nouveau terminal et lance :")
        print("   python embed_service/main.py")
        return

    # Ingestion
    ingest_icp_profiles()
    ingest_product_knowledge()
    ingest_objections()
    ingest_qualification_rules()

    # Pour ingérer un PDF, décommente :
    # ingest_pdf("./docs/brochure.pdf", "product_knowledge", {"type": "brochure"})

    print("\n" + "="*55)
    print("  INGESTION TERMINÉE ✅")
    print("="*55)
    print("\n  icp_profiles       : 3 documents")
    print("  product_knowledge  : 3 documents")
    print("  objections_library : 5 documents")
    print("  qualification_rules: 2 documents")
    print("\n→ Prochaine étape : python test_rag.py")
    print()


if __name__ == "__main__":
    main()
