Clinic Management
=================

Clinic Management is an Odoo 19 application that runs the day to day of a
clinic: patients, doctors, appointments, consultations, prescriptions,
charges, a dashboard and graph reports for the manager.

It only depends on ``base``, ``mail``, ``hr`` and ``web``, so it installs on a
clean database and does not drag in sales or accounting.

Screenshots
-----------

Dashboard
~~~~~~~~~

.. image:: static/description/screenshots/01-dashboard.png
   :alt: Clinic dashboard with live KPIs and panels
   :width: 100%

Patients, grouped by status, with photo, code, age, doctor and appointment count
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: static/description/screenshots/02-patients-kanban.png
   :alt: Patients kanban grouped by status
   :width: 100%

Patient form: status, personal and contact data, smart buttons to the
appointments, consultations and prescriptions of the patient, and the chatter
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: static/description/screenshots/03-patient-form.png
   :alt: Patient form with smart buttons
   :width: 100%

Appointments in the calendar, coloured per doctor
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: static/description/screenshots/04-appointments-calendar.png
   :alt: Appointment calendar coloured by doctor
   :width: 100%

Consultation with the vitals, the BMI computed from weight and height, the
diagnosis, the follow-up date, the prescriptions and the charges
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: static/description/screenshots/05-consultation-form.png
   :alt: Consultation form with vitals
   :width: 100%

Patient list with the code, the last visit and the status, new patients
highlighted and inactive ones dimmed
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: static/description/screenshots/06-patients-list.png
   :alt: Patient list with decorations
   :width: 100%

Appointments per doctor, one series per status
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: static/description/screenshots/07-appointments-graph.png
   :alt: Appointments graph per doctor
   :width: 100%

Appointment list with the status badge, today's rows highlighted, no-shows in
red and cancelled ones dimmed
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: static/description/screenshots/08-appointments-list.png
   :alt: Appointment list with decorations
   :width: 100%

Prescription PDF on the clinic letterhead, with the patient and doctor blocks,
the medicine lines and the signature
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

.. image:: static/description/screenshots/09-prescription-pdf.png
   :alt: Printable prescription PDF
   :width: 100%

Features
--------

**Patients**
  A patient is built on a contact, so the photo, phone, email and address stay
  in the address book. The patient adds a code (``PAT/0001``), gender, birthdate
  with a computed age, blood type, emergency contact, allergies, notes, a
  status (new, active, inactive), a primary doctor and smart buttons to the
  appointments, consultations and prescriptions of that patient. The kanban
  groups patients by status and shows the photo and the appointment count; the
  list highlights new patients and dims the inactive ones.

**Doctors**
  A doctor is an employee of the clinic with a specialization, a license
  number, a consultation fee, a weekly availability (day, from, to) and a color
  used in the calendar. The doctor form shows the appointments, consultations
  and patients of that doctor.

**Appointments**
  Patient, doctor, start, duration with a computed end, reason, internal note
  and a workflow: draft, confirmed, in progress, done, plus cancelled and
  no-show. The calendar colors every appointment with the color of its doctor.
  A constraint refuses a second appointment for the same doctor while another
  one is still running at that time, and a daily scheduled action flags the
  confirmed appointments whose slot ended two hours ago as no-shows.

**Consultations**
  Created from an appointment with one click. Records the vitals (temperature,
  systolic and diastolic pressure, pulse, weight, height) with the BMI computed
  as weight in kg divided by the square of the height in metres, and its
  category; the symptoms, the diagnosis, the notes and the follow-up date; the
  prescriptions and the charges of the visit. Closing a consultation closes its
  appointment.

**Prescriptions**
  A header (patient, doctor, date, consultation) with medicine lines: medicine,
  dose, frequency, duration in days and instructions, plus an advice field. The
  prescription prints on a clean A4 PDF from the *Print* menu.

**Medicines and services**
  A small catalogue of medicines (name, form, strength) and of clinic services
  (name, code, category, price), shipped with a few common entries so the
  screens are usable on the first day.

**Charges**
  A charge is a service given to a patient with an amount and a payment state
  (unpaid, paid) and its payment date. Charges hang off the consultation, so the
  revenue of the clinic is reported without any accounting module.

**Dashboard**
  A dashboard record shows live KPIs: appointments today, patients today,
  appointments to confirm, consultations this week, revenue this month, new
  patients this month and the outstanding amount. Each card opens the matching
  list. Four panels show today's appointments, the upcoming follow-ups, the
  outstanding charges and the newest patients.

**Reporting**
  Graph and pivot views for the appointments per doctor and status, the
  consultations per week and the revenue per month and per service.

Installation
------------

1. Copy the ``clinic_management`` folder into an addons directory of your Odoo
   19 installation (or add its parent folder to ``addons_path``).
2. Update the app list and install **Clinic Management**.
3. Open the **Clinic** app.

On the command line:

.. code-block:: bash

   odoo-bin -c odoo.conf -d my_database -i clinic_management --stop-after-init

After the install:

* the administrator already has the Manager role, so the app opens directly;
* create the specializations in **Configuration > Specializations**;
* flag an employee as a doctor and give it a specialization, a license number,
  a fee and its weekly availability;
* register the patients, then book the appointments from the calendar.

Roles
-----

The module adds a **Clinic** privilege with three groups:

* **Receptionist**: patients, appointments and charges; reads the clinical data,
* **Doctor**: adds consultations, vitals and prescriptions,
* **Manager**: full access, including the configuration, the reports and the
  deletion.

A user given any clinic role becomes an internal user, which is what the backend
needs. Record rules keep every record inside the companies the user is allowed
to work in.

Scheduled actions
-----------------

=============================  =========  ===================================
Name                           Frequency  What it does
=============================  =========  ===================================
Clinic: flag missed            1 / day    Moves the confirmed appointments
appointments                              whose slot ended two hours ago to
                                          *No Show*.
=============================  =========  ===================================

Technical notes
---------------

* Models: ``clinic.patient``, ``clinic.doctor``, ``clinic.availability``,
  ``clinic.appointment``, ``clinic.consultation``, ``clinic.prescription``,
  ``clinic.prescription.line``, ``clinic.medicine``, ``clinic.service``,
  ``clinic.charge``, ``clinic.specialization`` and ``clinic.dashboard``.
* ``clinic.patient`` links to ``res.partner`` through a many2one, not by
  inheritance, so the same contact can be a patient, a supplier or a customer
  without conflict.
* ``clinic.doctor`` links to ``hr.employee``, so the HR record stays the single
  source for the name, the photo and the user.
* ``hr.employee`` gets ``is_clinic_doctor``, the doctor profile and its
  specialization, plus a button that opens the doctor form.
* The references come from ``ir.sequence``: ``PAT/``, ``APT/``, ``CONS/`` and
  ``RX/``.
* The prescription PDF is a QWeb report; the backend style lives in
  ``static/src/scss/clinic.scss`` and is scoped to the clinic views.
* The module was installed and tested on Odoo 19.0 (19.0 branch) with
  PostgreSQL 16, on a fresh database.

Roadmap
-------

* Patient portal with the next appointment and the prescriptions.
* Recurring appointments and reminders by SMS or WhatsApp.
* Invoice generation through ``account`` when the clinic wants real accounting.

License
-------

LGPL-3.0 or later. See https://www.gnu.org/licenses/lgpl-3.0.html.

Author: Abdelrahman Soliman.
