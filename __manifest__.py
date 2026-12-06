# -*- coding: utf-8 -*-
# Copyright 2026 Abdelrahman Soliman
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0).
{
    "name": "Clinic Management",
    "version": "19.0.1.0.0",
    "category": "Services/Health",
    "summary": "Run a clinic from Odoo: patients, doctors, appointments, "
               "consultations, prescriptions and revenue",
    "description": """
Clinic Management
=================

One application for the whole clinic: the front desk, the doctors and the
manager.

* **Patients** linked to contacts, with a code, photo, age, blood type,
  emergency contact, allergies and smart buttons to their appointments,
  consultations and prescriptions.
* **Doctors** linked to employees, with a specialization, a license number,
  a consultation fee, a weekly availability and a color in the calendar.
* **Appointments** in a calendar coloured per doctor, with a workflow from
  draft to done, no-shows, and a constraint that stops double booking.
* **Consultations** with vitals (temperature, blood pressure, pulse, weight,
  height and a BMI computed from them), symptoms, diagnosis, follow-up date,
  prescriptions and charges.
* **Prescriptions** with their medicine lines and a printable A4 PDF.
* **Medicines and services** as a small catalogue, and **charges** with a
  payment state so the revenue can be reported without accounting.
* **Dashboard** with live KPIs and panels, each card drilling into its list.
* **Reporting** with graph and pivot views for appointments, consultations
  and revenue.

The module only depends on base, mail, hr and web, so it installs on a clean
Odoo 19 database.
""",
    "author": "Abdelrahman Soliman",
    "maintainer": "Abdelrahman Soliman",
    "website": "https://github.com/3bdo72",
    "license": "LGPL-3",
    "depends": [
        "base",
        "mail",
        "hr",
        "web",
    ],
    "data": [
        "security/clinic_groups.xml",
        "security/ir.model.access.csv",
        "security/clinic_rules.xml",
        "data/clinic_sequence.xml",
        "data/clinic_data.xml",
        "data/clinic_cron.xml",
        "report/clinic_prescription_report.xml",
        "views/clinic_patient_views.xml",
        "views/clinic_doctor_views.xml",
        "views/clinic_appointment_views.xml",
        "views/clinic_consultation_views.xml",
        "views/clinic_prescription_views.xml",
        "views/clinic_charge_views.xml",
        "views/clinic_config_views.xml",
        "views/clinic_dashboard_views.xml",
        "views/clinic_report_views.xml",
        "views/hr_employee_views.xml",
        "views/clinic_menu.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "clinic_management/static/src/scss/clinic.scss",
        ],
        "web.report_assets_common": [
            "clinic_management/static/src/scss/clinic_report.scss",
        ],
    },
    "images": ["static/description/banner.png"],
    "installable": True,
    "application": True,
    "auto_install": False,
}
