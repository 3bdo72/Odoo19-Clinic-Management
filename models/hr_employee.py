# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import api, fields, models


class HrEmployee(models.Model):
    _inherit = "hr.employee"

    is_clinic_doctor = fields.Boolean(
        string="Doctor", help="Flag this employee as a doctor of the clinic."
    )
    clinic_doctor_id = fields.Many2one(
        "clinic.doctor", string="Doctor Profile", compute="_compute_clinic_doctor"
    )
    clinic_specialization_id = fields.Many2one(
        "clinic.specialization", string="Specialization",
        compute="_compute_clinic_doctor",
    )

    @api.depends("is_clinic_doctor")
    def _compute_clinic_doctor(self):
        doctors = self.env["clinic.doctor"].search(
            [("employee_id", "in", self.ids)]
        )
        by_employee = {doctor.employee_id.id: doctor for doctor in doctors}
        for employee in self:
            doctor = by_employee.get(employee.id)
            employee.clinic_doctor_id = doctor
            employee.clinic_specialization_id = doctor.specialization_id

    def action_open_clinic_doctor(self):
        self.ensure_one()
        return {
            "type": "ir.actions.act_window",
            "name": "Doctor Profile",
            "res_model": "clinic.doctor",
            "view_mode": "form",
            "res_id": self.clinic_doctor_id.id or False,
            "target": "current",
            "context": {"default_employee_id": self.id},
        }
