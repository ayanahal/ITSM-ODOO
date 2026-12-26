
from odoo import fields, models
from odoo.exceptions import UserError


class ItsmServiceCategory(models.Model):
    _inherit = "itsm.service.category"

    helpdesk_category_id = fields.Many2one(
        comodel_name="helpdesk.ticket.category",
        string="Catégorie OCA Helpdesk",
        ondelete="restrict",
        copy=False,
        index=True,
        help="Catégorie Helpdesk associée à cette catégorie ITSM.",
    )

    def action_sync_helpdesk_category(self):
        for category in self:
            helpdesk_category = category.helpdesk_category_id

            if not helpdesk_category:
                raise UserError(
                    "Veuillez d'abord sélectionner une catégorie "
                    "OCA Helpdesk."
                )

            values = {
                "name": category.name,
                "sequence": category.sequence,
                "active": category.active,
            }

            if category.team_id:
                if not category.team_id.helpdesk_team_id:
                    raise UserError(
                        "L'équipe ITSM associée à cette catégorie "
                        "ne possède pas encore d'équipe OCA Helpdesk."
                    )

                values["default_team_id"] = (
                    category.team_id.helpdesk_team_id.id
                )

            if category.parent_id:
                if not category.parent_id.helpdesk_category_id:
                    raise UserError(
                        "La catégorie parente doit d'abord être "
                        "associée à une catégorie OCA Helpdesk."
                    )

                values["parent_id"] = (
                    category.parent_id.helpdesk_category_id.id
                )

            helpdesk_category.write(values)

        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Synchronisation terminée",
                "message": "La catégorie Helpdesk a été mise à jour.",
                "type": "success",
                "sticky": False,
            },
        }
