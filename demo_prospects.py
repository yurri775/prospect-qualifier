import requests, json, time

url = "http://localhost:5678/webhook/lead-intake"

prospects = [
    # HOT
    {
        "email": "sarah.martin@growthsaas.io",
        "firstname": "Sarah", "lastname": "Martin",
        "company": "GrowthSaaS", "jobtitle": "VP Sales",
        "phone": "+33 6 12 34 56 78",
        "message": "On est 45 personnes, SaaS B2B RH, budget 15k ce trimestre. Taux de conversion 3%, je veux une demo cette semaine."
    },
    {
        "email": "pierre.nguyen@fintech-scale.com",
        "firstname": "Pierre", "lastname": "Nguyen",
        "company": "FinTech Scale", "jobtitle": "CEO",
        "phone": "+33 6 98 76 54 32",
        "message": "Startup FinTech 90 personnes, Series A 8M boucle en janvier. Je recrute 5 commerciaux, budget valide 25k, je dois demarrer avant fin mars."
    },
    {
        "email": "julia.costa@scaleup-tech.com",
        "firstname": "Julia", "lastname": "Costa",
        "company": "ScaleUp Tech", "jobtitle": "Head of Revenue",
        "phone": "+33 7 45 23 67 89",
        "message": "On est 120 personnes, SaaS logistique B2B, 500 leads par mois dont 80% hors-cible. Budget commercial 50k ce trimestre, je veux demarrer le mois prochain."
    },
    {
        "email": "alexandre.dupont@saas-crm.fr",
        "firstname": "Alexandre", "lastname": "Dupont",
        "company": "SaaS CRM Pro", "jobtitle": "CTO & Co-fondateur",
        "phone": "+33 6 55 44 33 22",
        "message": "Notre equipe sales perd 3h par jour a trier des leads. 60 personnes, SaaS B2B, budget 20k valide par le board, on veut implementer cette solution dans les 2 semaines."
    },
    {
        "email": "nadia.benali@rh-solutions.com",
        "firstname": "Nadia", "lastname": "Benali",
        "company": "RH Solutions", "jobtitle": "CEO",
        "phone": "+33 6 77 88 99 00",
        "message": "Agence RH 30 personnes, on croule sous les candidatures non qualifiees. Budget 8k ce trimestre, je cherche une solution IA urgente, je decide seule."
    },
    # WARM
    {
        "email": "claire.bernard@agence-creative.fr",
        "firstname": "Claire", "lastname": "Bernard",
        "company": "Agence Creative", "jobtitle": "Directrice",
        "phone": "+33 6 11 22 33 44",
        "message": "On gere nos 30 leads par mois dans Excel, budget limite 4000 euros par an. On est 8 personnes, je decide avec mon associe d'ici 2 mois."
    },
    {
        "email": "thomas.girard@consulting-b2b.fr",
        "firstname": "Thomas", "lastname": "Girard",
        "company": "Consulting B2B", "jobtitle": "Directeur Commercial",
        "phone": "+33 7 33 44 55 66",
        "message": "Cabinet conseil 20 personnes, on traite 80 leads par mois manuellement. Budget a valider avec la direction, probablement possible ce semestre."
    },
    {
        "email": "sophie.lambert@marketing-agency.com",
        "firstname": "Sophie", "lastname": "Lambert",
        "company": "Digital Marketing Agency", "jobtitle": "CEO",
        "phone": "+33 6 22 11 55 77",
        "message": "Agence marketing 25 personnes, on a un probleme de qualification de nos leads entrants. Budget autour de 5000 euros, decision d'ici 2 mois."
    },
    {
        "email": "remi.fontaine@startup-retail.io",
        "firstname": "Remi", "lastname": "Fontaine",
        "company": "RetailTech", "jobtitle": "VP Operations",
        "phone": "+33 7 66 55 44 33",
        "message": "Startup retail B2B 35 personnes, on veut automatiser notre process commercial. Budget pas encore valide mais probablement disponible en Q2."
    },
    # COLD
    {
        "email": "kevin.dubois@freelance.com",
        "firstname": "Kevin", "lastname": "Dubois",
        "company": "Freelance", "jobtitle": "Developpeur independant",
        "phone": "+33 6 00 11 22 33",
        "message": "Juste curieux de voir ce que vous proposez. Pas de budget prevu, peut-etre l'annee prochaine si ca m interesse."
    },
    {
        "email": "lucie.morel@petite-asso.org",
        "firstname": "Lucie", "lastname": "Morel",
        "company": "Association FormaPro", "jobtitle": "Responsable",
        "phone": "+33 6 44 55 66 77",
        "message": "Association loi 1901, on cherche un outil pour gerer nos benevoles. Pas de budget commercial, on cherche quelque chose de gratuit ou proche de zero."
    },
    {
        "email": "hugo.petit@ecommerce-bio.fr",
        "firstname": "Hugo", "lastname": "Petit",
        "company": "Bio & Nature Shop", "jobtitle": "Gerant",
        "phone": "+33 7 99 88 77 66",
        "message": "E-commerce B2C bio, 3 personnes. On cherche a mieux gerer nos clients mais on n a pas vraiment d equipe commerciale ni de budget pour ca cette annee."
    },
    # DISQUALIFIED
    {
        "email": "marc.leroy@enterprise-corp.fr",
        "firstname": "Marc", "lastname": "Leroy",
        "company": "EnterpriseCorp", "jobtitle": "Chef de projet IT",
        "phone": "+33 1 23 45 67 89",
        "message": "Je fais une etude de marche pour ma direction. Processus appel d offres, decision en comite de 8 personnes, delai minimum 18 mois. Pas de budget alloue."
    },
    {
        "email": "isabelle.martin@secteur-public.gouv.fr",
        "firstname": "Isabelle", "lastname": "Martin",
        "company": "Ministere de l Education", "jobtitle": "Responsable SI",
        "phone": "+33 1 40 00 11 22",
        "message": "Service public, on a des appels d offres obligatoires, le cycle d achat dure en general 24 mois minimum. Pas de budget commercial prevu."
    },
    {
        "email": "jean.dupuis@tres-petite-boite.com",
        "firstname": "Jean", "lastname": "Dupuis",
        "company": "Tres Petite Boite", "jobtitle": "Auto-entrepreneur",
        "phone": "+33 6 11 00 99 88",
        "message": "Auto-entrepreneur, je travaille seul. Je cherche juste a comparer les prix, budget max 500 euros par an, pas de projet concret pour l instant."
    },
]

print("=" * 55)
print("  ENVOI DE %d PROSPECTS DEMO" % len(prospects))
print("=" * 55)

ok, err = 0, 0
for i, p in enumerate(prospects, 1):
    name = p['firstname'] + " " + p['lastname']
    print(f"[{i:02d}/{len(prospects)}] {name} | {p['company']} | {p['phone']}")
    try:
        r = requests.post(url, json=p, timeout=15)
        if r.status_code == 200:
            print(f"       -> OK")
            ok += 1
        else:
            print(f"       -> ERREUR {r.status_code}: {r.text[:80]}")
            err += 1
    except Exception as e:
        print(f"       -> TIMEOUT/ERR: {e}")
        err += 1
    if i < len(prospects):
        time.sleep(2)

print()
print("=" * 55)
print(f"  TERMINE : {ok} OK / {err} erreurs")
print("  Attends 60 secondes que Groq traite tout.")
print("  Puis verifie HubSpot et Slack.")
print("=" * 55)
