# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class ClinicPatient(models.Model):
    _name = "clinic.patient"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Patient"
    _order = "code desc"
    _check_company_auto = True

    partner_id = fields.Many2one(
        "res.partner", string="Contact", required=True, ondelete="restrict",
        index=True, tracking=True, check_company=True,
    )
    code = fields.Char(
        string="Patient Code", readonly=True, copy=False, index=True,
        default=lambda self: self.env["ir.sequence"].next_by_code("clinic.patient") or "/",
    )
    name = fields.Char(
        string="Name", related="partner_id.name", store=True, readonly=False,
        tracking=True,
    )
    phone = fields.Char(
        string="Phone", related="partner_id.phone", store=True, readonly=False
    )
    email = fields.Char(
        string="Email", related="partner_id.email", store=True, readonly=False
    )
    image_1920 = fields.Image(
        string="Photo", related="partner_id.image_1920", readonly=False
    )
    image_128 = fields.Image(
        string="Photo (small)", related="partner_id.image_128", readonly=False
    )
    gender = fields.Selection(
        selection=[("male", "Male"), ("female", "Female"), ("other", "Other")],
        string="Gender",
    )
    birthdate = fields.Date(string="Birthdate")
    age = fields.Integer(string="Age", compute="_compute_age", store=True)
    blood_type = fields.Selection(
        selection=[
            ("a+", "A+"), ("a-", "A-"),
            ("b+", "B+"), ("b-", "B-"),
            ("ab+", "AB+"), ("ab-", "AB-"),
            ("o+", "O+"), ("o-", "O-"),
        ],
        string="Blood Type",
    )
    emergency_contact_name = fields.Char(string="Emergency Contact")
    emergency_contact_phone = fields.Char(string="Emergency Phone")
    allergies = fields.Text(string="Allergies")
    notes = fields.Text(string="Notes")
    status = fields.Selection(
        selection=[
            ("new", "New"),
            ("active", "Active"),
            ("inactive", "Inactive"),
        ],
        string="Status", default="new", required=True, tracking=True,
    )
    doctor_id = fields.Many2one(
        "clinic.doctor", string="Primary Doctor", ondelete="set null"
    )
    patient_since = fields.Date(
        string="Patient Since", default=fields.Date.context_today
    )
    last_visit = fields.Date(string="Last Visit", compute="_compute_last_visit")
    company_id = fields.Many2one(
        "res.company", string="Company", required=True, index=True,
        default=lambda self: self.env.company,
    )
    appointment_count = fields.Integer(
        string="Appointments", compute="_compute_counts"
    )
    consultation_count = fields.Integer(
        string="Consultations", compute="_compute_counts"
    )
    prescription_count = fields.Integer(
        string="Prescriptions", compute="_compute_counts"
    )
    appointment_ids = fields.One2many(
        "clinic.appointment", "patient_id", string="Appointment History"
    )
    consultation_ids = fields.One2many(
        "clinic.consultation", "patient_id", string="Consultation History"
    )
    prescription_ids = fields.One2many(
        "clinic.prescription", "patient_id", string="Prescription History"
    )

    @api.depends("birthdate")
    def _compute_age(self):
        today = fields.Date.context_today(self)
        for patient in self:
            if patient.birthdate:
                patient.age = relativedelta(today, patient.birthdate).years
            else:
                patient.age = 0

    @api.depends("consultation_ids.date")
    def _compute_last_visit(self):
        for patient in self:
            dates = [consultation.date for consultation in patient.consultation_ids if consultation.date]
            patient.last_visit = max(dates).date() if dates else False

    def _compute_counts(self):
        for patient in self:
            patient.appointment_count = len(patient.appointment_ids)
            patient.consultation_count = len(patient.consultation_ids)
            patient.prescription_count = len(patient.prescription_ids)

    def action_view_appointments(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "clinic_management.clinic_appointment_action"
        )
        action["domain"] = [("patient_id", "=", self.id)]
        action["context"] = {"default_patient_id": self.id}
        return action

    def action_view_consultations(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "clinic_management.clinic_consultation_action"
        )
        action["domain"] = [("patient_id", "=", self.id)]
        action["context"] = {"default_patient_id": self.id}
        return action

    def action_view_prescriptions(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "clinic_management.clinic_prescription_action"
        )
        action["domain"] = [("patient_id", "=", self.id)]
        action["context"] = {"default_patient_id": self.id}
        return action

    def action_schedule_appointment(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "New Appointment",
            "res_model": "clinic.appointment",
            "view_mode": "form",
            "target": "current",
            "context": {
                "default_patient_id": self.id,
                "default_doctor_id": self.doctor_id.id or False,
            },
        }
