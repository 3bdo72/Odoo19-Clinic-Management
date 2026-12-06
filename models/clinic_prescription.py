# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ClinicPrescription(models.Model):
    _name = "clinic.prescription"
    _inherit = ["mail.thread"]
    _description = "Prescription"
    _order = "date desc, id desc"
    _check_company_auto = True

    name = fields.Char(
        string="Reference", readonly=True, copy=False, index=True,
        default=lambda self: self.env["ir.sequence"].next_by_code("clinic.prescription") or "/",
    )
    consultation_id = fields.Many2one(
        "clinic.consultation", string="Consultation", ondelete="set null",
        copy=False,
    )
    patient_id = fields.Many2one(
        "clinic.patient", string="Patient", required=True, ondelete="restrict",
        index=True, tracking=True, check_company=True,
    )
    doctor_id = fields.Many2one(
        "clinic.doctor", string="Doctor", required=True, ondelete="restrict",
        index=True, tracking=True,
    )
    date = fields.Date(string="Date", required=True, default=fields.Date.context_today)
    line_ids = fields.One2many(
        "clinic.prescription.line", "prescription_id", string="Medicine Lines"
    )
    medicine_count = fields.Integer(
        string="Medicines", compute="_compute_medicine_count"
    )
    note = fields.Text(string="Advice")
    company_id = fields.Many2one(
        "res.company", string="Company", required=True, index=True,
        default=lambda self: self.env.company,
    )

    @api.depends("line_ids")
    def _compute_medicine_count(self):
        for prescription in self:
            prescription.medicine_count = len(prescription.line_ids)

    @api.onchange("consultation_id")
    def _onchange_consultation_id(self):
        if self.consultation_id:
            self.patient_id = self.consultation_id.patient_id
            self.doctor_id = self.consultation_id.doctor_id


class ClinicPrescriptionLine(models.Model):
    _name = "clinic.prescription.line"
    _description = "Prescription Line"
    _order = "sequence, id"

    prescription_id = fields.Many2one(
        "clinic.prescription", string="Prescription", required=True,
        ondelete="cascade", index=True,
    )
    sequence = fields.Integer(string="Order", default=10)
    medicine_id = fields.Many2one(
        "clinic.medicine", string="Medicine", required=True, ondelete="restrict"
    )
    dose = fields.Char(string="Dose", help="For example 1 tablet.")
    frequency = fields.Selection(
        selection=[
            ("once", "Once a day"),
            ("twice", "Twice a day"),
            ("thrice", "Three times a day"),
            ("four", "Four times a day"),
            ("six_hours", "Every 6 hours"),
            ("as_needed", "As needed"),
        ],
        string="Frequency", default="twice",
    )
    duration_days = fields.Integer(string="Days", default=5)
    instructions = fields.Char(string="Instructions", help="For example after meals.")
    frequency_label = fields.Char(
        string="Frequency (print)", compute="_compute_frequency_label"
    )
    company_id = fields.Many2one(
        "res.company", string="Company", related="prescription_id.company_id",
        store=True, readonly=True,
    )

    @api.depends("frequency")
    def _compute_frequency_label(self):
        selection = dict(self._fields["frequency"].selection)
        for line in self:
            line.frequency_label = selection.get(line.frequency, "")

    @api.constrains("duration_days")
    def _check_duration(self):
        for line in self:
            if line.duration_days < 0:
                raise ValidationError("The duration of a treatment cannot be negative.")
