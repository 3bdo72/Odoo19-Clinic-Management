# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import fields, models


class ClinicMedicine(models.Model):
    _name = "clinic.medicine"
    _description = "Medicine"
    _order = "name"

    name = fields.Char(string="Medicine", required=True, index=True)
    form = fields.Selection(
        selection=[
            ("tablet", "Tablet"),
            ("capsule", "Capsule"),
            ("syrup", "Syrup"),
            ("injection", "Injection"),
            ("cream", "Cream"),
            ("drops", "Drops"),
            ("inhaler", "Inhaler"),
            ("other", "Other"),
        ],
        string="Form",
        default="tablet",
        required=True,
    )
    strength = fields.Char(string="Strength", help="For example 500 mg.")
    note = fields.Text(string="Note")
    active = fields.Boolean(string="Active", default=True)
    prescription_line_count = fields.Integer(
        string="Prescribed", compute="_compute_prescription_line_count"
    )

    def _compute_prescription_line_count(self):
        line_model = self.env["clinic.prescription.line"]
        for medicine in self:
            medicine.prescription_line_count = line_model.search_count(
                [("medicine_id", "=", medicine.id)]
            )
