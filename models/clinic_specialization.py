# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
from odoo import fields, models


class ClinicSpecialization(models.Model):
    _name = "clinic.specialization"
    _description = "Medical Specialization"
    _order = "name"

    name = fields.Char(string="Specialization", required=True, translate=True)
    code = fields.Char(string="Code", help="Short code used in reports.")
    description = fields.Text(string="Description")
    active = fields.Boolean(string="Active", default=True)
    doctor_count = fields.Integer(string="Doctors", compute="_compute_doctor_count")

    def _compute_doctor_count(self):
        doctor_model = self.env["clinic.doctor"]
        for specialization in self:
            specialization.doctor_count = doctor_model.search_count(
                [("specialization_id", "=", specialization.id)]
            )
