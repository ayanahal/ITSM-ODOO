{
    "name": "ITSM SLA View",
    "version": "19.0.1.0.0",
    "category": "Services/IT",
    "summary": "Affiche les informations SLA sur les tickets Helpdesk",
    "description": """
ITSM SLA View

Ajoute l'affichage des informations SLA (SLA, Deadline, Statut) :
- dans le formulaire des tickets Helpdesk
- dans la vue liste des tickets
    """,
    "author": "Aya & Safaa",
    "license": "LGPL-3",
    "depends": [
        "helpdesk_mgmt",
        "helpdesk_mgmt_sla",
    ],
    "data": [
        "views/helpdesk_ticket_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "sequence": 50,
}
