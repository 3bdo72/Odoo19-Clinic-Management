# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import ValidationError


class ClinicAppointment(models.Model):
    _name = "clinic.appointment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _description = "Appointment"
    _order = "start desc"
    _check_company_auto = True

    name = fields.Char(
        string="Reference", readonly=True, copy=False, index=True,
        default=lambda self: self.env["ir.sequence"].next_by_code("clinic.appointment") or "/",
    )
    patient_id = fields.Many2one(
        "clinic.patient", string="Patient", required=True, ondelete="restrict",
        index=True, tracking=True, check_company=True,
    )
    doctor_id = fields.Many2one(
        "clinic.doctor", string="Doctor", required=True, ondelete="restrict",
        index=True, tracking=True,
    )
    start = fields.Datetime(
        string="Start",
        required=True,
        default=lambda self: fields.Datetime.now() + timedelta(hours=1),
        tracking=True,
    )
    duration = fields.Integer(
        string="Duration (min)", default=30, required=True,
        help="Length of the appointment in minutes.",
    )
    end = fields.Datetime(
        string="End", compute="_compute_end", store=True, readonly=True
    )
    date = fields.Date(
        string="Day", compute="_compute_date", store=True, readonly=True
    )
    is_today = fields.Boolean(string="Today", compute="_compute_is_today")
    reason = fields.Text(string="Reason")
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("confirmed", "Confirmed"),
            ("in_progress", "In Progress"),
            ("done", "Done"),
            ("cancelled", "Cancelled"),
            ("no_show", "No Show"),
        ],
        string="Status", default="draft", required=True, tracking=True,
        group_expand="_group_expand_state",
    )
    consultation_id = fields.Many2one(
        "clinic.consultation", string="Consultation", readonly=True, copy=False
    )
    consultation_count = fields.Integer(
        string="Consultations", compute="_compute_consultation_count"
    )
    color = fields.Integer(
        string="Color", related="doctor_id.color", store=True, readonly=True
    )
    note = fields.Text(string="Internal Note")
    company_id = fields.Many2one(
        "res.company", string="Company", required=True, index=True,
        default=lambda self: self.env.company,
    )

    @api.depends("start", "duration")
    def _compute_end(self):
        for appointment in self:
            if appointment.start:
                appointment.end = appointment.start + timedelta(
                    minutes=appointment.duration or 0
                )
            else:
                appointment.end = False

    @api.depends("start")
    def _compute_date(self):
        for appointment in self:
            if appointment.start:
                appointment.date = fields.Datetime.context_timestamp(
                    self, appointment.start
                ).date()
            else:
                appointment.date = False

    @api.depends("date")
    def _compute_is_today(self):
        today = fields.Date.context_today(self)
        for appointment in self:
            appointment.is_today = appointment.date == today

    @api.depends("consultation_id")
    def _compute_consultation_count(self):
        for appointment in self:
            appointment.consultation_count = 1 if appointment.consultation_id else 0

    def _compute_display_name(self):
        for appointment in self:
            if appointment.patient_id:
                appointment.display_name = "%s · %s" % (
                    appointment.name or "New",
                    appointment.patient_id.name,
                )
            else:
                appointment.display_name = appointment.name or "New"

    @api.model
    def _group_expand_state(self, states, domain):
        return [key for key, _label in self._fields["state"].selection]

    @api.constrains("doctor_id", "start", "end", "state")
    def _check_double_booking(self):
        for appointment in self:
            if appointment.state in ("cancelled", "no_show"):
                continue
            if not (appointment.doctor_id and appointment.start and appointment.end):
                continue
            clash = self.search_count(
                [
                    ("id", "!=", appointment.id),
                    ("doctor_id", "=", appointment.doctor_id.id),
                    ("state", "not in", ("cancelled", "no_show")),
                    ("start", "<", appointment.end),
                    ("end", ">", appointment.start),
                ]
            )
            if clash:
                raise ValidationError(
                    "Doctor %s already has an appointment at that time.\n"
                    "Pick another slot or cancel the overlapping appointment."
                    % appointment.doctor_id.name
                )

    @api.constrains("duration")
    def _check_duration(self):
        for appointment in self:
            if appointment.duration <= 0:
                raise ValidationError("The duration of an appointment must be positive.")

    # ------------------------------------------------------------------
    # Workflow
    # ------------------------------------------------------------------
    def action_confirm(self):
        self.write({"state": "confirmed"})

    def action_start(self):
        self.write({"state": "in_progress"})

    def action_done(self):
        self.write({"state": "done"})

    def action_cancel(self):
        self.write({"state": "cancelled"})

    def action_no_show(self):
        self.write({"state": "no_show"})

    def action_reset_draft(self):
        self.write({"state": "draft"})

    def action_create_consultation(self):
        self.ensure_one()
        consultation = self.env["clinic.consultation"].create(
            {
                "appointment_id": self.id,
                "patient_id": self.patient_id.id,
                "doctor_id": self.doctor_id.id,
                "company_id": self.company_id.id,
            }
        )
        self.write({"state": "in_progress", "consultation_id": consultation.id})
        return {
            "type": "ir.actions.act_window",
            "name": "Consultation",
            "res_model": "clinic.consultation",
            "view_mode": "form",
            "res_id": consultation.id,
            "target": "current",
        }

    def action_view_consultation(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Consultation",
            "res_model": "clinic.consultation",
            "view_mode": "form",
            "res_id": self.consultation_id.id,
            "target": "current",
        }

    @api.model
    def _cron_flag_no_show(self):
        """Confirmed appointments whose slot ended two hours ago are no-shows."""
        limit = fields.Datetime.now() - timedelta(hours=2)
        missed = self.search([("state", "=", "confirmed"), ("end", "<", limit)])
        missed.write({"state": "no_show"})
        return True
