
import re

from odoo import api, fields, models
from odoo.exceptions import ValidationError


CODE_PATTERN = re.compile(r"[A-Z0-9][A-Z0-9_-]{0,19}")


class ItsmServiceCategory(models.Model):
    _name = "itsm.service.category"
    _description = "Catégorie de service IT"
    _order = "sequence, name, id"
    _parent_store = True

    _code_unique = models.Constraint(
        "UNIQUE(code)",
        "Ce code de catégorie existe déjà.",
    )

    _sequence_nonnegative = models.Constraint(
        "CHECK(sequence >= 0)",
        "L'ordre doit être positif ou nul.",
    )

    # ---------------------------------------------------------
    # CATEGORY IDENTITY
    # ---------------------------------------------------------

    name = fields.Char(
        string="Nom de la catégorie",
        required=True,
        index=True,
        translate=False,
        help="Nom explicite de la catégorie de service.",
    )

    code = fields.Char(
        string="Code",
        required=True,
        copy=False,
        index=True,
        help="Code unique de la catégorie (20 caractères maximum).",
    )

    description = fields.Text(
        string="Description",
        help="Description du périmètre et des services concernés.",
    )

    sequence = fields.Integer(
        string="Ordre",
        default=10,
        index=True,
        help="Détermine l'ordre d'affichage des catégories.",
    )

    # ---------------------------------------------------------
    # HIERARCHY
    # ---------------------------------------------------------

    parent_id = fields.Many2one(
        comodel_name="itsm.service.category",
        string="Catégorie parente",
        index=True,
        ondelete="restrict",
        help="Catégorie de niveau supérieur, si elle existe.",
    )

    parent_path = fields.Char(
        index=True,
    )

    child_ids = fields.One2many(
        comodel_name="itsm.service.category",
        inverse_name="parent_id",
        string="Sous-catégories",
        help="Catégories rattachées à cette catégorie.",
    )

    # ---------------------------------------------------------
    # RESPONSIBILITY
    # ---------------------------------------------------------

    team_id = fields.Many2one(
        comodel_name="itsm.support.team",
        string="Équipe responsable",
        ondelete="restrict",
        index=True,
        help="Équipe chargée du traitement des demandes "
             "liées à cette catégorie.",
    )

    # ---------------------------------------------------------
    # STATUS
    # ---------------------------------------------------------

    active = fields.Boolean(
        string="Actif",
        default=True,
        index=True,
        help="Désactive la catégorie sans supprimer son historique.",
    )

    # ---------------------------------------------------------
    # DATA NORMALIZATION
    # ---------------------------------------------------------

    @api.model
    def _normalize_values(self, values):
        """Nettoie les valeurs avant leur enregistrement."""
        vals = values.copy()

        for field_name in ("name", "description"):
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
        for category in self:
            if not category.name or not category.name.strip():
                raise ValidationError(
                    "Le nom de la catégorie est obligatoire."
                )

            if (
                not category.code
                or not CODE_PATTERN.fullmatch(category.code)
            ):
                raise ValidationError(
                    "Le code de la catégorie doit contenir entre 1 et "
                    "20 caractères : lettres majuscules, chiffres, "
                    "tirets ou underscores. Il doit commencer par "
                    "une lettre ou un chiffre."
                )

    @api.constrains("parent_id")
    def _check_parent_recursion(self):
        for category in self:
            if category.parent_id and category.parent_id == category:
                raise ValidationError(
                    "Une catégorie ne peut pas être sa propre parente."
                )

            if not category._check_recursion():
                raise ValidationError(
                    "Cette opération créerait une boucle dans "
                    "la hiérarchie des catégories."
                )

    @api.constrains("sequence")
    def _check_sequence(self):
        for category in self:
            if category.sequence < 0:
                raise ValidationError(
                    "L'ordre doit être positif ou nul."
                )

    # ---------------------------------------------------------
    # BUSINESS ACTIONS
    # ---------------------------------------------------------

    def action_toggle_active(self):
        for category in self:
            category.write({"active": not category.active})

    def action_archive(self):
        self.write({"active": False})

    def action_restore(self):
        self.write({"active": True})
