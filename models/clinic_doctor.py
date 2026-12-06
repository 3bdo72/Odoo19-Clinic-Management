# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
import random

from odoo import api, fields, models
from odoo.exceptions import ValidationError

WEEKDAYS = [
    ("0", "Monday"),
    ("1", "Tuesday"),
    ("2", "Wednesday"),
    ("3", "Thursday"),
    ("4", "Friday"),
    ("5", "Saturday"),
    ("6", "Sunday"),
]


class ClinicDoctor(models.Model):
    _name = "clinic.doctor"
    _inherit = ["mail.thread"]
    _description = "Doctor"
    _order = "name"

    employee_id = fields.Many2one(
        "hr.employee", string="Employee", required=True, ondelete="cascade",
        index=True, tracking=True,
    )
    name = fields.Char(
        string="Doctor", related="employee_id.name", store=True, readonly=True
    )
    image_128 = fields.Image(
        string="Photo", related="employee_id.image_128", readonly=True
    )
    user_id = fields.Many2one(
        "res.users", string="User", related="employee_id.user_id",
        store=True, readonly=True,
    )
    company_id = fields.Many2one(
        "res.company", string="Company", related="employee_id.company_id",
        store=True, readonly=True,
    )
    currency_id = fields.Many2one(
        "res.currency", string="Currency", related="company_id.currency_id",
        readonly=True,
    )
    specialization_id = fields.Many2one(
        "clinic.specialization", string="Specialization", required=True,
        ondelete="restrict", tracking=True,
    )
    license_number = fields.Char(string="License Number")
    consultation_fee = fields.Monetary(
        string="Consultation Fee", currency_field="currency_id", default=0.0,
    )
    color = fields.Integer(
        string="Color", default=lambda self: random.randint(1, 11),
        help="Color of the appointments of this doctor in the calendar.",
    )
    notes = fields.Text(string="Notes")
    active = fields.Boolean(string="Active", default=True)
    availability_ids = fields.One2many(
        "clinic.availability", "doctor_id", string="Weekly Availability"
    )
    availability_summary = fields.Char(
        string="Availability", compute="_compute_availability_summary"
    )
    appointment_count = fields.Integer(
        string="Appointments", compute="_compute_counts"
    )
    consultation_count = fields.Integer(
        string="Consultations", compute="_compute_counts"
    )
    patient_count = fields.Integer(string="Patients", compute="_compute_counts")

    _employee_uniq = models.Constraint(
        "UNIQUE (employee_id)",
        "This employee already has a doctor profile.",
    )

    def _compute_availability_summary(self):
        for doctor in self:
            chunks = []
            for line in doctor.availability_ids.sorted(
                lambda item: (item.weekday, item.hour_from)
            ):
                label = dict(WEEKDAYS).get(line.weekday, "")
                chunks.append(
                    "%s %05.2f-%05.2f" % (label[:3], line.hour_from, line.hour_to)
                )
            doctor.availability_summary = " | ".join(chunks)

    def _compute_counts(self):
        appointment_model = self.env["clinic.appointment"]
        consultation_model = self.env["clinic.consultation"]
        for doctor in self:
            doctor.appointment_count = appointment_model.search_count(
                [("doctor_id", "=", doctor.id)]
            )
            doctor.consultation_count = consultation_model.search_count(
                [("doctor_id", "=", doctor.id)]
            )
            doctor.patient_count = len(
                appointment_model.search(
                    [("doctor_id", "=", doctor.id)]
                ).patient_id
            )

    def action_view_appointments(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "clinic_management.clinic_appointment_action"
        )
        action["domain"] = [("doctor_id", "=", self.id)]
        action["context"] = {"default_doctor_id": self.id}
        return action

    def action_view_consultations(self):
        self.ensure_one()
        action = self.env["ir.actions.act_window"]._for_xml_id(
            "clinic_management.clinic_consultation_action"
        )
        action["domain"] = [("doctor_id", "=", self.id)]
        return action


class ClinicAvailability(models.Model):
    _name = "clinic.availability"
    _description = "Doctor Availability"
    _order = "weekday, hour_from"

    doctor_id = fields.Many2one(
        "clinic.doctor", string="Doctor", required=True, ondelete="cascade"
    )
    weekday = fields.Selection(
        selection=WEEKDAYS, string="Day", required=True, default="0"
    )
    hour_from = fields.Float(string="From", required=True, default=9.0)
    hour_to = fields.Float(string="To", required=True, default=17.0)

    @api.constrains("hour_from", "hour_to")
    def _check_hours(self):
        for line in self:
            if line.hour_from >= line.hour_to:
                raise ValidationError(
                    "The end of an availability slot must be after its start."
                )
