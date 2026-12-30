from odoo import api, fields, models, _
from odoo.exceptions import UserError


class ItsmChange(models.Model):
    _name = "itsm.change"
    _description = "Changement ITSM"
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

    change_type = fields.Selection(
        [
            ("standard", "Standard"),
            ("normal", "Normal"),
            ("urgent", "Urgent"),
        ],
        string="Type de changement",
        default="normal",
        required=True,
        tracking=True,
    )
    risk_level = fields.Selection(
        [
            ("low", "Faible"),
            ("medium", "Moyen"),
            ("high", "Élevé"),
        ],
        string="Niveau de risque",
        default="low",
        tracking=True,
    )
    state = fields.Selection(
        [
            ("draft", "Brouillon"),
            ("submitted", "Soumis"),
            ("approved", "Approuvé"),
            ("in_progress", "En cours"),
            ("done", "Terminé"),
            ("cancelled", "Annulé"),
        ],
        string="État",
        default="draft",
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
    requested_by = fields.Many2one(
        "res.users",
        string="Demandé par",
        default=lambda self: self.env.user,
        tracking=True,
    )

    planned_start = fields.Datetime(string="Début planifié", tracking=True)
    planned_end = fields.Datetime(string="Fin planifiée", tracking=True)
    actual_start = fields.Datetime(string="Début réel", readonly=True, tracking=True)
    actual_end = fields.Datetime(string="Fin réelle", readonly=True, tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("Nouveau")) == _("Nouveau"):
                vals["name"] = self.env["ir.sequence"].next_by_code("itsm.change") or _("Nouveau")
        return super().create(vals_list)

    def action_submit(self):
        for rec in self:
            if rec.state != "draft":
                raise UserError(_("Seul un changement en brouillon peut être soumis."))
            rec.state = "submitted"

    def action_approve(self):
        for rec in self:
            if rec.state != "submitted":
                raise UserError(_("Seul un changement soumis peut être approuvé."))
            rec.state = "approved"

    def action_start(self):
        for rec in self:
            if rec.state != "approved":
                raise UserError(_("Seul un changement approuvé peut être démarré."))
            rec.state = "in_progress"
            rec.actual_start = fields.Datetime.now()

    def action_done(self):
        for rec in self:
            if rec.state != "in_progress":
                raise UserError(_("Seul un changement en cours peut être terminé."))
            rec.state = "done"
            rec.actual_end = fields.Datetime.now()

    def action_cancel(self):
        for rec in self:
            if rec.state in ("done", "cancelled"):
                raise UserError(_("Ce changement ne peut plus être annulé."))
            rec.state = "cancelled"

    def action_reset_draft(self):
        for rec in self:
            rec.state = "draft"
