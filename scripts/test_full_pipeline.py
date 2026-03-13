"""
Test de bout en bout du pipeline de qualification BANT.
Envoie un faux prospect au webhook N8N et vérifie le résultat dans HubSpot.

Usage : python scripts/test_full_pipeline.py
"""

import requests
import json
import time
from dotenv import load_dotenv
import os

load_dotenv()

N8N_HOST = os.getenv("N8N_HOST", "localhost")
N8N_WEBHOOK_URL = f"http://{N8N_HOST}:5678/webhook/lead-intake"
HUBSPOT_API_KEY = os.getenv("HUBSPOT_API_KEY")


# Prospects de test — couvrent tous les scénarios
TEST_LEADS = [
    {
        "label": "🔥 HOT — CEO SaaS avec budget et urgence",
        "expected": "hot",
        "payload": {
            "firstname": "Thomas",
            "lastname": "Dupont",
            "email": "thomas.dupont@testsaas-hot.com",
            "company": "ScaleTech SaaS",
            "jobtitle": "CEO",
            "message": (
                "Bonjour, je suis CEO d'une startup SaaS de 80 personnes. "
                "On a levé 3M€ il y a 6 mois et on cherche à automatiser notre processus "
                "de qualification. Nos 5 commerciaux passent trop de temps sur des leads froids. "
                "Budget de 15k€ prévu pour ce trimestre. Je veux une démo cette semaine si possible."
            ),
            "source": "web",
        },
    },
    {
        "label": "🟡 WARM — Manager commercial intéressé mais doit valider",
        "expected": "warm",
        "payload": {
            "firstname": "Sophie",
            "lastname": "Martin",
            "email": "sophie.martin@testconseil-warm.com",
            "company": "Conseil & Performance",
            "jobtitle": "Responsable Commercial",
            "message": (
                "Bonjour, j'ai vu votre solution sur LinkedIn. "
                "On est une agence de conseil de 25 personnes et on gère nos leads sur Excel. "
                "Ça commence à devenir compliqué avec la croissance. "
                "Je dois en parler à mon associé pour le budget mais ça m'intéresse vraiment. "
                "Vous proposez un essai gratuit ?"
            ),
            "source": "email",
        },
    },
    {
        "label": "🔵 COLD — Curiosité, pas de projet défini",
        "expected": "cold",
        "payload": {
            "firstname": "Marc",
            "lastname": "Leroy",
            "email": "marc.leroy@testpme-cold.com",
            "company": "PME Leroy",
            "jobtitle": "Commercial",
            "message": (
                "Bonjour, j'ai vu votre outil. On a peut-être besoin de quelque chose comme ça "
                "mais pas tout de suite. On gère encore bien avec notre CRM actuel. "
                "Peut-être l'année prochaine si on recrute d'autres commerciaux. "
                "Vous pouvez m'envoyer de la documentation ?"
            ),
            "source": "web",
        },
    },
    {
        "label": "❌ DISQUALIFIED — Hors cible total",
        "expected": "disqualified",
        "payload": {
            "firstname": "Julie",
            "lastname": "Bernard",
            "email": "julie.bernard@testparticulier-dis.com",
            "company": "",
            "jobtitle": "Particulier",
            "message": (
                "Bonjour, je suis auto-entrepreneuse, je travaille seule. "
                "Je cherche quelque chose de gratuit ou très pas cher pour gérer mes 3-4 contacts. "
                "Vous avez une version gratuite ?"
            ),
            "source": "web",
        },
    },
]


def send_lead(payload: dict) -> dict:
    """Envoie un lead au webhook N8N."""
    try:
        r = requests.post(
            N8N_WEBHOOK_URL,
            json=payload,
            timeout=30,
            headers={"Content-Type": "application/json"},
        )
        if r.status_code in (200, 201):
            return {"success": True, "response": r.json() if r.text else {}}
        return {"success": False, "error": f"HTTP {r.status_code}: {r.text[:200]}"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "N8N non accessible — vérifie que Docker est lancé"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def check_hubspot_contact(email: str) -> dict | None:
    """Cherche un contact dans HubSpot par email et retourne ses propriétés BANT."""
    if not HUBSPOT_API_KEY or "REMPLACE" in HUBSPOT_API_KEY:
        return None

    props = "bant_total_score,bant_qualification,bant_summary,bant_budget_score,bant_authority_score,bant_need_score,bant_timeline_score"
    url = f"https://api.hubapi.com/crm/v3/objects/contacts/search"
    payload = {
        "filterGroups": [{"filters": [{"propertyName": "email", "operator": "EQ", "value": email}]}],
        "properties": props.split(","),
        "limit": 1,
    }
    headers = {"Authorization": f"Bearer {HUBSPOT_API_KEY}", "Content-Type": "application/json"}
    r = requests.post(url, json=payload, headers=headers)
    if r.status_code == 200 and r.json().get("results"):
        return r.json()["results"][0]["properties"]
    return None


def main():
    print("\n" + "="*60)
    print("  TEST PIPELINE COMPLET — Agent BANT Qualification")
    print("="*60)

    results = []

    for i, test in enumerate(TEST_LEADS, 1):
        print(f"\n[{i}/{len(TEST_LEADS)}] {test['label']}")
        print(f"  Email  : {test['payload']['email']}")
        print(f"  Société: {test['payload'].get('company', 'N/A')}")
        print(f"  Attendu: {test['expected']}")

        # Envoi au webhook N8N
        result = send_lead(test["payload"])

        if not result["success"]:
            print(f"  ❌ Erreur envoi : {result['error']}")
            results.append({"label": test["label"], "status": "error"})
            continue

        print(f"  ✅ Lead envoyé à N8N")

        # Attendre le traitement (N8N + Claude API + HubSpot)
        print(f"  ⏳ Attente traitement (15s)...")
        time.sleep(15)

        # Vérifier dans HubSpot
        contact = check_hubspot_contact(test["payload"]["email"])
        if contact:
            score = contact.get("bant_total_score", "N/A")
            qualification = contact.get("bant_qualification", "N/A")
            summary = (contact.get("bant_summary", "") or "")[:80]
            match = qualification == test["expected"]

            print(f"  📊 Score BANT   : {score}/100")
            print(f"  🏷️  Qualification: {qualification} {'✅' if match else '⚠️ (différent de attendu)'}")
            print(f"  📝 Résumé       : {summary}...")
            results.append({"label": test["label"], "status": "ok", "match": match, "score": score})
        else:
            print(f"  ℹ️  Contact non trouvé dans HubSpot (normal si HubSpot non configuré)")
            print(f"     → Vérifie dans N8N : http://localhost:5678 > Executions")
            results.append({"label": test["label"], "status": "no_hubspot"})

    # ── Résumé ────────────────────────────────────────────────────────────────
    print("\n" + "="*60)
    print("  RÉSUMÉ DES TESTS")
    print("="*60)
    for r in results:
        if r["status"] == "error":
            print(f"  ❌ {r['label'][:45]:<45} ERREUR")
        elif r["status"] == "no_hubspot":
            print(f"  ℹ️  {r['label'][:45]:<45} OK (sans HubSpot)")
        elif r.get("match"):
            print(f"  ✅ {r['label'][:45]:<45} CORRECT (score: {r['score']})")
        else:
            print(f"  ⚠️  {r['label'][:45]:<45} Score inattendu (score: {r.get('score', 'N/A')})")

    print()
    print("Logs détaillés : http://localhost:5678 > Executions")
    print()


if __name__ == "__main__":
    main()
