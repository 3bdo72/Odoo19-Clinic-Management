# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models


class ClinicCharge(models.Model):
    _name = "clinic.charge"
    _description = "Clinic Charge"
    _order = "create_date desc, id desc"
    _check_company_auto = True

    name = fields.Char(
        string="Description", compute="_compute_name", store=True,
        readonly=False, required=True, precompute=True,
    )
    consultation_id = fields.Many2one(
        "clinic.consultation", string="Consultation", ondelete="cascade",
        index=True,
    )
    patient_id = fields.Many2one(
        "clinic.patient", string="Patient", required=True, ondelete="restrict",
        index=True, check_company=True,
    )
    service_id = fields.Many2one(
        "clinic.service", string="Service", ondelete="restrict"
    )
    amount = fields.Monetary(
        string="Amount", currency_field="currency_id", required=True
    )
    payment_state = fields.Selection(
        selection=[("unpaid", "Unpaid"), ("paid", "Paid")],
        string="Payment", default="unpaid", required=True,
    )
    payment_date = fields.Date(string="Payment Date", readonly=True)
    currency_id = fields.Many2one(
        "res.currency", string="Currency", related="company_id.currency_id",
        readonly=True,
    )
    company_id = fields.Many2one(
        "res.company", string="Company", required=True, index=True,
        default=lambda self: self.env.company,
    )

    @api.depends("service_id.name")
    def _compute_name(self):
        for charge in self:
            if not charge.name:
                charge.name = charge.service_id.name or "Charge"

    @api.onchange("service_id")
    def _onchange_service_id(self):
        if self.service_id:
            self.amount = self.service_id.price

    @api.onchange("consultation_id")
    def _onchange_consultation_id(self):
        if self.consultation_id:
            self.patient_id = self.consultation_id.patient_id

    def action_mark_paid(self):
        self.write(
            {"payment_state": "paid", "payment_date": fields.Date.context_today(self)}
        )

    def action_mark_unpaid(self):
        self.write({"payment_state": "unpaid", "payment_date": False})
