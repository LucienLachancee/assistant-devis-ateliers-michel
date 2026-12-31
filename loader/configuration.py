"""Connaissances métier absentes de l'Excel, nécessaires pour construire le graphe."""

# Hiérarchie des catégories : catégorie -> catégorie parente (None pour la racine).
CATEGORIES = {
    "Menuiserie": None,
    "Menuiserie extérieure": "Menuiserie",
    "Fenêtres": "Menuiserie extérieure",
    "Fenêtres Alu": "Fenêtres",
    "Fenêtres PVC": "Fenêtres",
    "Fenêtres Bois": "Fenêtres",
    "Baies Vitrées": "Menuiserie extérieure",
    "Portes d'entrée": "Menuiserie extérieure",
    "Fermetures": "Menuiserie extérieure",
    "Volets Roulants": "Fermetures",
    "Agencement intérieur": "Menuiserie",
    "Agencement sur mesure": "Agencement intérieur",
}

# Ce que mesure la colonne « Coef_Uw_Thermique » selon la catégorie du produit.
TYPE_PERFORMANCE = {
    "Fenêtres Alu": "uw",
    "Fenêtres PVC": "uw",
    "Fenêtres Bois": "uw",
    "Baies Vitrées": "uw",
    "Portes d'entrée": "ud",
    "Volets Roulants": "delta_r",
}

# Règles de TVA : à quelle catégorie elles se rattachent et quand elles s'appliquent.
# La plus petite priorité l'emporte parmi les règles applicables.
LOGEMENT = ["habitation"]
TOUS_USAGES = ["habitation", "professionnel"]
REGLES_TVA = {
    "RGE-FEN-01": {"categorie": "Fenêtres", "priorite": 1, "seuil_type": "uw",
                   "exige_logement_plus_2_ans": True, "usages": LOGEMENT},
    "RGE-BAIE-02": {"categorie": "Baies Vitrées", "priorite": 1, "seuil_type": "uw",
                    "exige_logement_plus_2_ans": True, "usages": LOGEMENT},
    "RGE-PORTE-03": {"categorie": "Portes d'entrée", "priorite": 1, "seuil_type": "ud",
                     "exige_logement_plus_2_ans": True, "usages": LOGEMENT},
    "RGE-VOLET-04": {"categorie": "Volets Roulants", "priorite": 1, "seuil_type": "delta_r",
                     "exige_logement_plus_2_ans": True, "usages": LOGEMENT},
    "TVA-RENO-STD-05": {"categorie": "Menuiserie extérieure", "priorite": 2, "seuil_type": None,
                        "exige_logement_plus_2_ans": True, "usages": LOGEMENT},
    "TVA-NEUF-AGENC-06": {"categorie": "Menuiserie", "priorite": 3, "seuil_type": None,
                          "exige_logement_plus_2_ans": False, "usages": TOUS_USAGES},
}

# Majorations : l'information du chantier qui les déclenche.
DECLENCHEURS_MAJORATION = {
    "MAJ-CHNT-DEPOSE-07": "depose",
    "MAJ-CHNT-ACCES-08": "acces",
    "MAJ-CHNT-CENTRE-09": "hyper_centre",
}

# Contraintes de pose. Seul le volet motorisé sur secteur demande un électricien :
# le volet solaire autonome n'est pas raccordé.
CONTRAINTES = [
    {
        "code": "ELEC-01",
        "libelle": "Intervention d'un électricien obligatoire",
        "produits": ["VR-ELEC-SOMFY-09"],
    },
]
