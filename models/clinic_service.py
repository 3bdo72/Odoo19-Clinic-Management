# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import fields, models


class ClinicService(models.Model):
    _name = "clinic.service"
    _description = "Clinic Service"
    _order = "name"

    name = fields.Char(string="Service", required=True)
    code = fields.Char(string="Code")
    category = fields.Selection(
        selection=[
            ("consultation", "Consultation"),
            ("procedure", "Procedure"),
            ("lab", "Laboratory"),
            ("imaging", "Imaging"),
            ("other", "Other"),
        ],
        string="Category",
        default="consultation",
        required=True,
    )
    price = fields.Monetary(
        string="Price", currency_field="currency_id", default=0.0
    )
    currency_id = fields.Many2one(
        "res.currency", string="Currency", related="company_id.currency_id",
        readonly=True,
    )
    company_id = fields.Many2one(
        "res.company", string="Company", required=True, index=True,
        default=lambda self: self.env.company,
    )
    active = fields.Boolean(string="Active", default=True)
