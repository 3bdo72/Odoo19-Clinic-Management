# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import timedelta

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models


class ClinicDashboard(models.Model):
    """Single record that shows the live indicators of the clinic."""

    _name = "clinic.dashboard"
    _description = "Clinic Dashboard"

    name = fields.Char(string="Dashboard", default="Clinic Dashboard", required=True)
    company_id = fields.Many2one(
        "res.company", string="Company", required=True, index=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(
        "res.currency", string="Currency", related="company_id.currency_id",
        readonly=True,
    )

    appointments_today = fields.Integer(
        string="Appointments Today", compute="_compute_kpi"
    )
    patients_today = fields.Integer(string="Patients Today", compute="_compute_kpi")
    pending_confirmations = fields.Integer(
        string="To Confirm", compute="_compute_kpi"
    )
    consultations_week = fields.Integer(
        string="Consultations This Week", compute="_compute_kpi"
    )
    revenue_month = fields.Monetary(
        string="Revenue This Month", currency_field="currency_id",
        compute="_compute_kpi",
    )
    new_patients_month = fields.Integer(
        string="New Patients", compute="_compute_kpi"
    )
    unpaid_amount = fields.Monetary(
        string="Outstanding", currency_field="currency_id", compute="_compute_kpi"
    )

    today_appointment_ids = fields.Many2many(
        "clinic.appointment", string="Today's Appointments",
        compute="_compute_panels",
    )
    follow_up_ids = fields.Many2many(
        "clinic.consultation", string="Upcoming Follow-ups",
        compute="_compute_panels",
    )
    unpaid_charge_ids = fields.Many2many(
        "clinic.charge", string="Outstanding Charges", compute="_compute_panels"
    )
    recent_patient_ids = fields.Many2many(
        "clinic.patient", string="Newest Patients", compute="_compute_panels"
    )

    def _company_domain(self):
        return [("company_id", "=", self.env.company.id)]

    def _compute_kpi(self):
        today = fields.Date.context_today(self)
        day_start = fields.Datetime.to_datetime(today)
        day_end = day_start + timedelta(days=1)
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=7)
        month_start = today.replace(day=1)
        next_month = month_start + relativedelta(months=1)
        Appointment = self.env["clinic.appointment"]
        Consultation = self.env["clinic.consultation"]
        Charge = self.env["clinic.charge"]
        Patient = self.env["clinic.patient"]
        company = self._company_domain()
        for dashboard in self:
            appointments = Appointment.search(
                company
                + [
                    ("start", ">=", day_start),
                    ("start", "<", day_end),
                    ("state", "!=", "cancelled"),
                ]
            )
            dashboard.appointments_today = len(appointments)
            dashboard.patients_today = len(appointments.patient_id)
            dashboard.pending_confirmations = Appointment.search_count(
                company
                + [
                    ("state", "=", "draft"),
                    ("start", ">=", day_start),
                ]
            )
            dashboard.consultations_week = Consultation.search_count(
                company
                + [
                    ("date", ">=", fields.Datetime.to_datetime(week_start)),
                    ("date", "<", fields.Datetime.to_datetime(week_end)),
                ]
            )
            paid_charges = Charge.search(
                company
                + [
                    ("payment_state", "=", "paid"),
                    ("payment_date", ">=", month_start),
                    ("payment_date", "<", next_month),
                ]
            )
            dashboard.revenue_month = sum(paid_charges.mapped("amount"))
            dashboard.new_patients_month = Patient.search_count(
                company
                + [
                    ("patient_since", ">=", month_start),
                    ("patient_since", "<", next_month),
                ]
            )
            unpaid = Charge.search(company + [("payment_state", "=", "unpaid")])
            dashboard.unpaid_amount = sum(unpaid.mapped("amount"))

    def _compute_panels(self):
        today = fields.Date.context_today(self)
        day_start = fields.Datetime.to_datetime(today)
        day_end = day_start + timedelta(days=1)
        Appointment = self.env["clinic.appointment"]
        Consultation = self.env["clinic.consultation"]
        Charge = self.env["clinic.charge"]
        Patient = self.env["clinic.patient"]
        company = self._company_domain()
        for dashboard in self:
            dashboard.today_appointment_ids = Appointment.search(
                company
                + [
                    ("start", ">=", day_start),
                    ("start", "<", day_end),
                    ("state", "!=", "cancelled"),
                ],
                order="start",
            )
            dashboard.follow_up_ids = Consultation.search(
                company
                + [
                    ("follow_up_date", ">=", today),
                    ("follow_up_date", "<=", today + timedelta(days=14)),
                ],
                order="follow_up_date",
                limit=10,
            )
            dashboard.unpaid_charge_ids = Charge.search(
                company + [("payment_state", "=", "unpaid")],
                order="create_date desc",
                limit=10,
            )
            dashboard.recent_patient_ids = Patient.search(
                company, order="create_date desc", limit=5
            )

    # ------------------------------------------------------------------
    # Drill down of the cards
    # ------------------------------------------------------------------
    def _open(self, xmlid, domain, context=None):
        action = self.env["ir.actions.act_window"]._for_xml_id(xmlid)
        action["domain"] = domain
        action["context"] = context or {}
        # The cards always land on a list, even when the action opens on a
        # calendar or a kanban by default.
        action["view_mode"] = "list,form"
        action["views"] = [(False, "list"), (False, "form")]
        return action

    def action_open_appointments_today(self):
        today = fields.Date.context_today(self)
        day_start = fields.Datetime.to_datetime(today)
        return self._open(
            "clinic_management.clinic_appointment_action",
            [
                ("start", ">=", day_start),
                ("start", "<", day_start + timedelta(days=1)),
                ("state", "!=", "cancelled"),
            ],
        )

    def action_open_patients_today(self):
        today = fields.Date.context_today(self)
        day_start = fields.Datetime.to_datetime(today)
        appointments = self.env["clinic.appointment"].search(
            self._company_domain()
            + [
                ("start", ">=", day_start),
                ("start", "<", day_start + timedelta(days=1)),
                ("state", "!=", "cancelled"),
            ]
        )
        return self._open(
            "clinic_management.clinic_patient_action",
            [("id", "in", appointments.patient_id.ids)],
        )

    def action_open_pending(self):
        today = fields.Date.context_today(self)
        return self._open(
            "clinic_management.clinic_appointment_action",
            [
                ("state", "=", "draft"),
                ("start", ">=", fields.Datetime.to_datetime(today)),
            ],
        )

    def action_open_consultations_week(self):
        today = fields.Date.context_today(self)
        week_start = today - timedelta(days=today.weekday())
        return self._open(
            "clinic_management.clinic_consultation_action",
            [
                ("date", ">=", fields.Datetime.to_datetime(week_start)),
                ("date", "<", fields.Datetime.to_datetime(week_start + timedelta(days=7))),
            ],
        )

    def action_open_revenue(self):
        today = fields.Date.context_today(self)
        month_start = today.replace(day=1)
        return self._open(
            "clinic_management.clinic_charge_action",
            [
                ("payment_state", "=", "paid"),
                ("payment_date", ">=", month_start),
                ("payment_date", "<", month_start + relativedelta(months=1)),
            ],
        )

    def action_open_new_patients(self):
        today = fields.Date.context_today(self)
        month_start = today.replace(day=1)
        return self._open(
            "clinic_management.clinic_patient_action",
            [
                ("patient_since", ">=", month_start),
                ("patient_since", "<", month_start + relativedelta(months=1)),
            ],
        )

    def action_open_unpaid(self):
        return self._open(
            "clinic_management.clinic_charge_action",
            [("payment_state", "=", "unpaid")],
        )

    def action_open_follow_ups(self):
        today = fields.Date.context_today(self)
        return self._open(
            "clinic_management.clinic_consultation_action",
            [
                ("follow_up_date", ">=", today),
                ("follow_up_date", "<=", today + timedelta(days=14)),
            ],
        )
