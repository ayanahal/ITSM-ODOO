
from odoo import api, fields, models
from odoo.exceptions import UserError


class ItsmSupportTeam(models.Model):
    _inherit = "itsm.support.team"

    helpdesk_team_id = fields.Many2one(
        comodel_name="helpdesk.ticket.team",
        string="Équipe OCA Helpdesk",
        ondelete="restrict",
        copy=False,
        index=True,
        help="Équipe Helpdesk associée à cette équipe ITSM.",
    )

    def action_sync_helpdesk_team(self):
        for team in self:
            helpdesk_team = team.helpdesk_team_id

            if not helpdesk_team:
                raise UserError(
                    "Veuillez d'abord sélectionner une équipe "
                    "OCA Helpdesk."
                )

            values = {
                "name": team.name,
                "user_ids": [(6, 0, team.member_ids.ids)],
            }

            if team.manager_id:
                values["user_id"] = team.manager_id.id

            helpdesk_team.write(values)

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Synchronisation terminée",
                "message": (
                    "Les informations de l'équipe Helpdesk "
                    "ont été mises à jour."
                ),
                "type": "success",
                "sticky": False,
            },
        }
