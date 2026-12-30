from odoo import api, fields, models


class HelpdeskTicket(models.Model):
    _inherit = "helpdesk.ticket"

    itsm_sla_deadline = fields.Datetime(
        string="Deadline SLA",
        compute="_compute_itsm_sla_info",
    )
    itsm_sla_status = fields.Selection(
        [
            ("none", "Aucun SLA"),
            ("ok", "Respecté"),
            ("expired", "Dépassé"),
        ],
        string="Statut SLA",
        compute="_compute_itsm_sla_info",
    )
    itsm_sla_name = fields.Char(
        string="SLA",
        compute="_compute_itsm_sla_info",
    )

    @api.depends(
        "ticket_sla_ids",
        "ticket_sla_ids.sla_id",
        "ticket_sla_ids.deadline",
        "ticket_sla_ids.state",
        "closed_date",
    )
    def _compute_itsm_sla_info(self):
        now = fields.Datetime.now()
        for ticket in self:
            ticket_slas = ticket.ticket_sla_ids.sorted(
                key=lambda sla: (
                    not bool(sla.deadline),
                    sla.deadline or now,
                    sla.id,
                )
            )
            if not ticket_slas:
                ticket.itsm_sla_name = False
                ticket.itsm_sla_deadline = False
                ticket.itsm_sla_status = "none"
                continue

            first = ticket_slas[0]
            ticket.itsm_sla_name = first.sla_id.name
            ticket.itsm_sla_deadline = first.deadline
            if (
                first.state == "expired"
                or (
                    first.deadline
                    and now > first.deadline
                    and not ticket.closed_date
                )
            ):
                ticket.itsm_sla_status = "expired"
            else:
                ticket.itsm_sla_status = "ok"
