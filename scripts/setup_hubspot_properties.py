"""
Crée automatiquement toutes les custom properties BANT dans HubSpot via l'API.
Lance UNE SEULE FOIS après avoir renseigné ta clé HubSpot dans .env

Usage : python scripts/setup_hubspot_properties.py
"""

import requests
from dotenv import load_dotenv
import os

load_dotenv()

HUBSPOT_API_KEY = os.getenv("HUBSPOT_API_KEY")
BASE_URL = "https://api.hubapi.com/crm/v3/properties/contacts"

HEADERS = {
    "Authorization": f"Bearer {HUBSPOT_API_KEY}",
    "Content-Type": "application/json",
}


# Définition des 9 propriétés BANT à créer
PROPERTIES = [
    {
        "name": "bant_budget_score",
        "label": "Budget Score",
        "type": "number",
        "fieldType": "number",
        "groupName": "contactinformation",
        "description": "Score BANT — Budget (0 à 25). Généré automatiquement par l'agent IA.",
    },
    {
        "name": "bant_authority_score",
        "label": "Authority Score",
        "type": "number",
        "fieldType": "number",
        "groupName": "contactinformation",
        "description": "Score BANT — Authority / Décideur (0 à 25). Généré automatiquement.",
    },
    {
        "name": "bant_need_score",
        "label": "Need Score",
        "type": "number",
        "fieldType": "number",
        "groupName": "contactinformation",
        "description": "Score BANT — Need / Besoin (0 à 25). Généré automatiquement.",
    },
    {
        "name": "bant_timeline_score",
        "label": "Timeline Score",
        "type": "number",
        "fieldType": "number",
        "groupName": "contactinformation",
        "description": "Score BANT — Timeline / Délai (0 à 25). Généré automatiquement.",
    },
    {
        "name": "bant_total_score",
        "label": "BANT Total Score",
        "type": "number",
        "fieldType": "number",
        "groupName": "contactinformation",
        "description": "Score BANT total (0 à 100). 70+ = HOT, 40-69 = WARM, 20-39 = COLD.",
    },
    {
        "name": "bant_qualification",
        "label": "Qualification Status",
        "type": "enumeration",
        "fieldType": "select",
        "groupName": "contactinformation",
        "description": "Statut de qualification BANT — hot / warm / cold / disqualified.",
        "options": [
            {"label": "🔥 Hot",          "value": "hot",          "displayOrder": 1},
            {"label": "🟡 Warm",         "value": "warm",         "displayOrder": 2},
            {"label": "🔵 Cold",         "value": "cold",         "displayOrder": 3},
            {"label": "❌ Disqualified", "value": "disqualified", "displayOrder": 4},
        ],
    },
    {
        "name": "bant_summary",
        "label": "BANT Summary",
        "type": "string",
        "fieldType": "textarea",
        "groupName": "contactinformation",
        "description": "Résumé de qualification généré par l'IA pour le commercial.",
    },
    {
        "name": "bant_qualified_at",
        "label": "Qualified At",
        "type": "date",
        "fieldType": "date",
        "groupName": "contactinformation",
        "description": "Date de la dernière qualification automatique BANT.",
    },
    {
        "name": "lead_source_channel",
        "label": "Source Channel",
        "type": "enumeration",
        "fieldType": "select",
        "groupName": "contactinformation",
        "description": "Canal d'entrée du lead.",
        "options": [
            {"label": "🌐 Web Form",   "value": "web",       "displayOrder": 1},
            {"label": "📧 Email",      "value": "email",     "displayOrder": 2},
            {"label": "💬 WhatsApp",   "value": "whatsapp",  "displayOrder": 3},
            {"label": "🏢 CRM",        "value": "crm",       "displayOrder": 4},
        ],
    },
]


def property_exists(name: str) -> bool:
    """Vérifie si une propriété existe déjà dans HubSpot."""
    r = requests.get(f"{BASE_URL}/{name}", headers=HEADERS)
    return r.status_code == 200


def create_property(prop: dict) -> bool:
    """Crée une propriété HubSpot. Retourne True si succès."""
    r = requests.post(BASE_URL, json=prop, headers=HEADERS)
    return r.status_code in (200, 201)


def main():
    print("\n" + "="*55)
    print("  SETUP HUBSPOT — Création des propriétés BANT")
    print("="*55)

    if not HUBSPOT_API_KEY or "REMPLACE" in HUBSPOT_API_KEY:
        print("\n❌ Clé HubSpot manquante dans .env")
        print("   → Ajoute HUBSPOT_API_KEY dans ton fichier .env")
        print("   → Obtenir sur : HubSpot > Settings > Integrations > Private Apps")
        return

    # Test de connexion
    test = requests.get(
        "https://api.hubapi.com/crm/v3/properties/contacts?limit=1",
        headers=HEADERS,
    )
    if test.status_code != 200:
        print(f"\n❌ Connexion HubSpot échouée (HTTP {test.status_code})")
        print("   → Vérifie ta clé API et ses permissions (scopes : crm.schemas.contacts.write)")
        return

    print(f"\n✅ Connecté à HubSpot")
    print("\nCréation des propriétés...\n")

    created = 0
    skipped = 0
    errors = 0

    for prop in PROPERTIES:
        name = prop["name"]
        if property_exists(name):
            print(f"  ⏭️  '{name}' existe déjà — ignoré")
            skipped += 1
        else:
            success = create_property(prop)
            if success:
                print(f"  ✅ '{name}' créée — {prop['label']}")
                created += 1
            else:
                print(f"  ❌ '{name}' — erreur de création")
                errors += 1

    print("\n" + "="*55)
    print(f"  Résultat : {created} créées | {skipped} existantes | {errors} erreurs")
    print("="*55)

    if errors == 0:
        print("\n✅ HubSpot prêt !")
        print("   → Vérifie sur : HubSpot > Contacts > Properties > Filter 'bant_'")
        print("   → Prochaine étape : importer les workflows N8N")
    print()


if __name__ == "__main__":
    main()
