
{
    "name": "ITSM Helpdesk Integration",
    "version": "19.0.1.0.0",
    "category": "Services/IT",
    "summary": "Intégration entre ITSM Base et OCA Helpdesk",
    "description": """
ITSM Helpdesk Integration

- Liaison des équipes ITSM avec les équipes OCA Helpdesk.
- Synchronisation des responsables et des membres.
- Liaison des catégories de services.
- Exploitation du moteur natif de gestion des tickets OCA.
    """,
    "author": "Aya & Safaa",
    "license": "LGPL-3",
    "depends": [
        "itsm_base",
        "helpdesk_mgmt",
    ],
    "data": [
        "views/support_team_views.xml",
        "views/service_category_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "sequence": 20,
}
