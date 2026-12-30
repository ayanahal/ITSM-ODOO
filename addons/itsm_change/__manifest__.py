{
    "name": "ITSM Change Management",
    "version": "19.0.1.0.0",
    "category": "Services/IT",
    "summary": "Gestion des changements ITIL",
    "description": """
ITSM Change Management - Gestion des changements ITIL.

Fonctionnalités :
- Cycle de vie complet : Brouillon → Soumis → Approuvé → En cours → Terminé / Annulé
- Type de changement (Standard, Normal, Urgent)
- Niveau de risque (Faible, Moyen, Élevé)
- Équipe et catégorie de service (liées à itsm_base)
- Suivi des modifications et activités (mail.thread)
    """,
    "author": "Aya & Safaa",
    "license": "LGPL-3",
    "depends": [
        "itsm_base",
        "mail",
    ],
    "data": [
        "security/ir.model.access.csv",
        "data/ir_sequence_data.xml",
        "views/itsm_change_views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "sequence": 30,
}