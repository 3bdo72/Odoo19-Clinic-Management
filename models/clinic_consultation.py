# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ClinicConsultation(models.Model):
    _name = "clinic.consultation"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Consultation"
    _order = "date desc"
    _check_company_auto = True

    name = fields.Char(
        string="Reference", readonly=True, copy=False, index=True,
        default=lambda self: self.env["ir.sequence"].next_by_code("clinic.consultation") or "/",
    )
    appointment_id = fields.Many2one(
        "clinic.appointment", string="Appointment", ondelete="set null",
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
    date = fields.Datetime(
        string="Date", required=True, default=fields.Datetime.now
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("in_progress", "In Progress"),
            ("done", "Done"),
        ],
        string="Status", default="in_progress", required=True, tracking=True,
    )
    # Vitals
    temperature = fields.Float(string="Temperature (°C)", digits=(3, 1))
    bp_systolic = fields.Integer(string="Systolic")
    bp_diastolic = fields.Integer(string="Diastolic")
    blood_pressure = fields.Char(
        string="Blood Pressure", compute="_compute_blood_pressure"
    )
    pulse = fields.Integer(string="Pulse (bpm)")
    weight = fields.Float(string="Weight (kg)", digits=(5, 1))
    height = fields.Float(string="Height (cm)", digits=(5, 1))
    bmi = fields.Float(
        string="BMI", compute="_compute_bmi", store=True, digits=(4, 1)
    )
    bmi_category = fields.Char(string="BMI Category", compute="_compute_bmi_category")
    # Clinical
    symptoms = fields.Text(string="Symptoms")
    diagnosis = fields.Text(string="Diagnosis")
    notes = fields.Text(string="Notes")
    follow_up_date = fields.Date(string="Follow-up Date")
    prescription_ids = fields.One2many(
        "clinic.prescription", "consultation_id", string="Prescription History"
    )
    prescription_count = fields.Integer(
        string="Prescriptions", compute="_compute_prescription_count"
    )
    charge_ids = fields.One2many(
        "clinic.charge", "consultation_id", string="Charges"
    )
    total_amount = fields.Monetary(
        string="Total", currency_field="currency_id", compute="_compute_amounts",
        store=True,
    )
    payment_state = fields.Selection(
        selection=[
            ("unpaid", "Unpaid"),
            ("partial", "Partially Paid"),
            ("paid", "Paid"),
            ("none", "No Charge"),
        ],
        string="Payment", compute="_compute_amounts", store=True,
    )
    currency_id = fields.Many2one(
        "res.currency", string="Currency", related="company_id.currency_id",
        readonly=True,
    )
    company_id = fields.Many2one(
        "res.company", string="Company", required=True, index=True,
        default=lambda self: self.env.company,
    )

    @api.depends("bp_systolic", "bp_diastolic")
    def _compute_blood_pressure(self):
        for consultation in self:
            if consultation.bp_systolic and consultation.bp_diastolic:
                consultation.blood_pressure = "%s/%s" % (
                    consultation.bp_systolic,
                    consultation.bp_diastolic,
                )
            else:
                consultation.blood_pressure = False

    @api.depends("weight", "height")
    def _compute_bmi(self):
        for consultation in self:
            if consultation.weight and consultation.height:
                consultation.bmi = consultation.weight / (
                    (consultation.height / 100.0) ** 2
                )
            else:
                consultation.bmi = 0.0


    @api.depends("weight", "height")
    def _compute_bmi_category(self):
        for consultation in self:
            value = 0.0
            if consultation.weight and consultation.height:
                value = consultation.weight / ((consultation.height / 100.0) ** 2)
            value = round(value, 1)  # match the BMI shown on the form
            if not value:
                consultation.bmi_category = False
            elif value < 18.5:
                consultation.bmi_category = "Underweight"
            elif value < 25:
                consultation.bmi_category = "Normal"
            elif value < 30:
                consultation.bmi_category = "Overweight"
            else:
                consultation.bmi_category = "Obese"

    @api.depends("prescription_ids")
    def _compute_prescription_count(self):
        for consultation in self:
            consultation.prescription_count = len(consultation.prescription_ids)

    @api.depends("charge_ids.amount", "charge_ids.payment_state")
    def _compute_amounts(self):
        for consultation in self:
            consultation.total_amount = sum(consultation.charge_ids.mapped("amount"))
            charges = consultation.charge_ids
            if not charges:
                consultation.payment_state = "none"
            elif all(charge.payment_state == "paid" for charge in charges):
                consultation.payment_state = "paid"
            elif any(charge.payment_state == "paid" for charge in charges):
                consultation.payment_state = "partial"
            else:
                consultation.payment_state = "unpaid"

    @api.constrains("bp_systolic", "bp_diastolic")
    def _check_blood_pressure(self):
        for consultation in self:
            if consultation.bp_systolic and consultation.bp_diastolic:
                if consultation.bp_systolic <= consultation.bp_diastolic:
                    raise ValidationError(
                        "The systolic pressure must be higher than the diastolic one."
                    )

    @api.onchange("appointment_id")
    def _onchange_appointment_id(self):
        if self.appointment_id:
            self.patient_id = self.appointment_id.patient_id
            self.doctor_id = self.appointment_id.doctor_id

    def action_done(self):
        self.write({"state": "done"})
        for consultation in self:
            if consultation.appointment_id:
                consultation.appointment_id.write({"state": "done"})

    def action_create_prescription(self):
        self.ensure_one()
        prescription = self.env["clinic.prescription"].create(
            {
                "consultation_id": self.id,
                "patient_id": self.patient_id.id,
                "doctor_id": self.doctor_id.id,
                "company_id": self.company_id.id,
            }
        )
        return {
            "type": "ir.actions.act_window",
            "name": "Prescription",
            "res_model": "clinic.prescription",
            "view_mode": "form",
            "res_id": prescription.id,
            "target": "current",
        }

    def action_view_prescriptions(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "clinic_management.clinic_prescription_action"
        )
        action["domain"] = [("consultation_id", "=", self.id)]
        action["context"] = {
            "default_consultation_id": self.id,
            "default_patient_id": self.patient_id.id,
            "default_doctor_id": self.doctor_id.id,
        }
        return action

    def action_add_charge(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "New Charge",
            "res_model": "clinic.charge",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_consultation_id": self.id,
                "default_patient_id": self.patient_id.id,
            },
        }
