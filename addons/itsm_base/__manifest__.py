
{
    "name": "ITSM Base",
    "version": "19.0.1.0.0",
    "category": "Services/IT",
    "summary": "Socle central de la plateforme ITSM",
    "description": """
ITSM Base - Socle commun de la plateforme ITSM.

Fonctionnalités :
- Gestion des équipes de support informatique.
- Gestion des catégories et sous-catégories de services.
- Gestion des responsables et des membres des équipes.
- Organisation hiérarchique du catalogue de services.
- Gestion des rôles et des permissions ITSM.
- Initialisation des comptes et données de démonstration.
- Identité visuelle et composants partagés.
- Architecture commune aux modules ITSM.
    """,
    "author": "Aya & Safaa",
    "license": "LGPL-3",

    "depends": [
        "base",
        "web",
    ],

    "data": [
        # Sécurité et permissions
        "security/itsm_security.xml",
        "security/ir.model.access.csv",

        # Données initiales
        "data/itsm_demo_data.xml",

        # Interfaces métier
        "views/support_team_views.xml",
        "views/service_category_views.xml",
    ],

    "assets": {
        "web.assets_backend": [
            "itsm_base/static/src/scss/itsm_variables.scss",
            "itsm_base/static/src/scss/itsm_components.scss",
            "itsm_base/static/src/scss/itsm_backend.scss",
            "itsm_base/static/src/scss/itsm_support_team.scss",
            "itsm_base/static/src/scss/itsm_service_category.scss",
        ],
    },

    "installable": True,
    "application": True,
    "auto_install": False,
    "sequence": 10,
}
