
import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError


CODE_PATTERN = re.compile(r"[A-Z0-9][A-Z0-9_-]{0,19}")


class ItsmSupportTeam(models.Model):
    _name = "itsm.support.team"
    _description = "Équipe de support IT"
    _order = "name, id"

    _code_unique = models.Constraint(
        "UNIQUE(code)",
        "Ce code d'équipe existe déjà.",
    )

    name = fields.Char(
        string="Nom de l'équipe",
        required=True,
        index=True,
        translate=False,
        help="Nom officiel de l'équipe de support.",
    )

    code = fields.Char(
        string="Code",
        required=True,
        copy=False,
        index=True,
        help="Code unique de l'équipe (20 caractères maximum).",
    )

    description = fields.Text(
        string="Description",
        help="Missions, périmètre et responsabilités de l'équipe.",
    )

    manager_id = fields.Many2one(
        comodel_name="res.users",
        string="Responsable",
        domain=[("share", "=", False)],
        ondelete="restrict",
        index=True,
        help="Responsable principal de l'équipe.",
    )

    member_ids = fields.Many2many(
        comodel_name="res.users",
        relation="itsm_support_team_user_rel",
        column1="team_id",
        column2="user_id",
        string="Membres",
        domain=[("share", "=", False)],
        help="Utilisateurs internes appartenant à cette équipe.",
    )

    member_count = fields.Integer(
        string="Nombre de membres",
        compute="_compute_member_count",
        help="Nombre de membres affectés à l'équipe.",
    )

    email = fields.Char(
        string="Adresse e-mail",
        help="Adresse de contact officielle de l'équipe.",
    )

    phone = fields.Char(
        string="Téléphone",
        help="Numéro de contact de l'équipe.",
    )

    active = fields.Boolean(
        string="Actif",
        default=True,
        index=True,
        help="Désactive l'équipe sans supprimer son historique.",
    )

    # ---------------------------------------------------------
    # COMPUTED FIELDS
    # ---------------------------------------------------------

    @api.depends("member_ids")
    def _compute_member_count(self):
        for team in self:
            team.member_count = len(team.member_ids)

    # ---------------------------------------------------------
    # DATA NORMALIZATION
    # ---------------------------------------------------------

    @api.model
    def _normalize_values(self, values):
        """Nettoie les valeurs textuelles avant leur enregistrement."""
        vals = values.copy()

        for field_name in ("name", "description", "email", "phone"):
            value = vals.get(field_name)

            if isinstance(value, str):
                value = value.strip()
                vals[field_name] = value or False

        if "code" in vals:
            code = vals["code"]

            if isinstance(code, str):
                vals["code"] = code.strip().upper()

        return vals

    # ---------------------------------------------------------
    # CREATE / WRITE
    # ---------------------------------------------------------

    @api.model_create_multi
    def create(self, vals_list):
        normalized_vals = [
            self._normalize_values(values)
            for values in vals_list
        ]
        return super().create(normalized_vals)

    def write(self, vals):
        normalized_vals = self._normalize_values(vals)
        return super().write(normalized_vals)

    # ---------------------------------------------------------
    # BUSINESS VALIDATIONS
    # ---------------------------------------------------------

    @api.constrains("name", "code")
    def _check_required_values(self):
        for team in self:
            if not team.name or not team.name.strip():
                raise ValidationError(
                    "Le nom de l'équipe est obligatoire."
                )

            if not team.code or not CODE_PATTERN.fullmatch(team.code):
                raise ValidationError(
                    "Le code de l'équipe doit contenir entre 1 et "
                    "20 caractères : lettres majuscules, chiffres, "
                    "tirets ou underscores. Il doit commencer par "
                    "une lettre ou un chiffre."
                )

    @api.constrains("email")
    def _check_email(self):
        email_pattern = re.compile(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        )

        for team in self:
            if team.email and not email_pattern.fullmatch(team.email):
                raise ValidationError(
                    "Veuillez saisir une adresse e-mail valide."
                )

    @api.constrains("manager_id", "member_ids")
    def _check_internal_users(self):
        for team in self:
            if team.manager_id and team.manager_id.share:
                raise ValidationError(
                    "Le responsable doit être un utilisateur interne."
                )

            external_members = team.member_ids.filtered(
                lambda user: user.share
            )

            if external_members:
                raise ValidationError(
                    "Seuls les utilisateurs internes peuvent "
                    "être membres d'une équipe de support."
                )

    # ---------------------------------------------------------
    # BUSINESS ACTIONS
    # ---------------------------------------------------------

    def action_toggle_active(self):
        for team in self:
            team.write({"active": not team.active})

    def action_archive(self):
        self.write({"active": False})

    def action_restore(self):
        self.write({"active": True})
