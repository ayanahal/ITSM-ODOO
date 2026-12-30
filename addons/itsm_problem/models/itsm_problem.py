from odoo import api, fields, models, _
from odoo.exceptions import UserError


class ItsmProblem(models.Model):
    _name = "itsm.problem"
    _description = "Problème ITSM"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"
    _rec_name = "name"

    name = fields.Char(
        string="Référence",
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("Nouveau"),
    )
    title = fields.Char(string="Titre", required=True, tracking=True)
    description = fields.Html(string="Description")

    priority = fields.Selection(
        [
            ("0", "Basse"),
            ("1", "Moyenne"),
            ("2", "Haute"),
            ("3", "Critique"),
        ],
        string="Priorité",
        default="1",
        tracking=True,
    )
    impact = fields.Selection(
        [
            ("low", "Faible"),
            ("medium", "Moyen"),
            ("high", "Élevé"),
        ],
        string="Impact",
        default="medium",
        tracking=True,
    )
    state = fields.Selection(
        [
            ("new", "Nouveau"),
            ("analyzed", "Analysé"),
            ("resolved", "Résolu"),
            ("closed", "Clôturé"),
        ],
        string="État",
        default="new",
        required=True,
        tracking=True,
    )

    team_id = fields.Many2one(
        "itsm.support.team",
        string="Équipe",
        tracking=True,
    )
    category_id = fields.Many2one(
        "itsm.service.category",
        string="Catégorie de service",
        tracking=True,
    )
    assigned_to = fields.Many2one(
        "res.users",
        string="Assigné à",
        default=lambda self: self.env.user,
        tracking=True,
    )

    ticket_ids = fields.Many2many(
        "helpdesk.ticket",
        "itsm_problem_helpdesk_ticket_rel",
        "problem_id",
        "ticket_id",
        string="Tickets liés",
    )

    root_cause = fields.Html(string="Cause racine")
    workaround = fields.Html(string="Solution de contournement")
    permanent_fix = fields.Html(string="Correctif permanent")

    resolved_date = fields.Datetime(string="Date de résolution", readonly=True, tracking=True)
    closed_date = fields.Datetime(string="Date de clôture", readonly=True, tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("Nouveau")) == _("Nouveau"):
                vals["name"] = self.env["ir.sequence"].next_by_code("itsm.problem") or _("Nouveau")
        return super().create(vals_list)

    def action_analyze(self):
        for rec in self:
            if rec.state != "new":
                raise UserError(_("Seul un problème nouveau peut être analysé."))
            rec.state = "analyzed"

    def action_resolve(self):
        for rec in self:
            if rec.state != "analyzed":
                raise UserError(_("Seul un problème analysé peut être résolu."))
            rec.state = "resolved"
            rec.resolved_date = fields.Datetime.now()

    def action_close(self):
        for rec in self:
            if rec.state != "resolved":
                raise UserError(_("Seul un problème résolu peut être clôturé."))
            rec.state = "closed"
            rec.closed_date = fields.Datetime.now()

    def action_reset_new(self):
        for rec in self:
            rec.state = "new"
