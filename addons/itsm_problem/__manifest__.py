{
    "name": "ITSM Problem Management",
    "version": "19.0.1.0.0",
    "category": "Services/IT",
    "summary": "Gestion des problèmes ITIL",
    "description": """
ITSM Problem Management - Gestion des problèmes ITIL.

Fonctionnalités :
- Cycle de vie : Nouveau → Analysé → Résolu → Clôturé
- Lien avec plusieurs tickets Helpdesk (cause racine)
- Cause racine et solution de contournement
- Équipe et catégorie de service (liées à itsm_base)
- Suivi des modifications et activités (mail.thread)
    """,
    "author": "Aya & Safaa",
    "license": "LGPL-3",
    "depends": [
        "itsm_base",
        "itsm_change",
        "helpdesk_mgmt",
        "mail",
    ],
    "data": [
        "security/ir.model.access.csv",
        "data/ir_sequence_data.xml",
        "views/itsm_problem_views.xml",
        "views/menus.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "sequence": 40,
}
