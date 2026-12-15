---
name: healthcare-domain
description: Use when handling clinical, patient or lab workflows.
---

# Healthcare domain

## When to Use

Use this for patient records, clinical workflows, emergency response, lab orders and results, hospital admission and discharge, prescriptions, telemedicine, or any feature where a wrong state could harm a person. This is orientation for product and engineering decisions. It is not medical advice, and clinical content needs a qualified clinician to approve it.

## Core concepts to model correctly

- **Patient identity:** one person, one identity. Family members, caregivers and doctors are relationships with a scope and a time window, not copies of the record.
- **Encounter:** a visit, admission, home visit or teleconsult. Has a start, status changes and an end.
- **Observation:** a vital sign or measurement with value, unit, time, device or source, and who recorded it. A sensor reading is an observation with source "device".
- **Order and result:** a lab or imaging order has a status (ordered, collected, received, resulted, validated, released). A result is not released until validated. Critical results need an acknowledgement.
- **Medication:** a prescription is an order from a registered clinician. Administration records who gave what, when. Changes need clinician authorisation. A device event (a dispenser compartment opening, a pillbox lid, a reminder sent, a voice message played) is an observation, never an administration: the dose stays "awaiting staff confirmation" until a named staff member records it with their id and time. Schedule, reminder and device signals never set a dose to given or taken.
- **Care plan:** goals, tasks, responsible role, due time, completion. Missed tasks escalate.
- **Consent:** who may see what, for which purpose, until when, and who granted it. Revocation takes effect at read time.

## Safety rules for software

- A notification is not an action. Never imply an ambulance, doctor or pharmacy has been dispatched or has accepted unless a real system confirmed it.
- Clinical thresholds (SpO2, heart rate, blood pressure, fall timing) are configuration. They need a named clinician's sign-off before real use. Until then, label every threshold "not yet clinically validated" in the stored record and in every output. Do not use the word demo in app or UI text.
- Physiological thresholds need a registered physician (MBBS), ideally with geriatrics, emergency or critical-care experience. A dentist or other non-physician qualification does not qualify. The licence must match the country where the patients live: an Indian NMC registration does not cover a home in the USA, so a US home needs a reviewer licensed in that state. Record the approver in the decision log with the sign-off date. For the role's duties, qualifications, independence rules and the approval record fields, see references/clinical-approver-role.md.
- AI may draft notes, summarise history, rephrase approved wording and suggest checks. It must not diagnose, prescribe, change a dose or schedule, or set or change an emergency severity. A clinician approves every draft before it enters the record.
- AI rephrasing of an approved template must be validated mechanically: every number, time, dose and medication name from the template must appear unchanged in the output, and no sentence may add a medical instruction. On failure, return the original template and record the fallback.
- Every AI output is labelled AI-generated and stored with its model, version, prompt-template version and time. Keep the raw data it summarises visible beside it.
- Attribution in a shared home: report a dose or reading for a person only when the platform has a person-level link. A sole resident is the only automatic link. A schedule-based or position-based assignment is "prescribed to", never "taken by". A shared device (for example one pulse oximeter used by two residents) stays unassigned until the person is recorded.
- Access to a patient is a scoped, audited grant. A clinician sees only the homes assigned to them, a family member sees only the household they are linked to, and every grant, change and revocation writes an audit row.
- A needs-review flag lists the recorded reasons it was derived from. Never show a reason the data does not contain, and show no flag without a reason.
- A clinician's review decision records the reviewer, time and decision, and changes review status only. It never changes the stored severity, and it never turns a placeholder threshold into a validated one.
- A review queue and its decision endpoint must use the same lookup. Every item the queue lists must be decidable, including items whose linked alert is already resolved. Test the decision for each item state the queue can show.
- Show time and source for every clinical value. Stale data must look stale.
- Missing data is not normal data. Show "not recorded" rather than zero.
- Alarms need an acknowledgement, an owner, and escalation when unacknowledged.
- An escalation path always needs a named responder, a timeout, and a visible label saying what the service is not (for example, "not an emergency service"). If the household has no responder, the alert has no escalation path and must not be presented as one.
- Show every recorded reading, but keep out-of-range alerts and escalations switched off for a real person until the threshold sign-off is recorded. A reading's display and its alert are two separate switches.
- Units matter. Store the unit with the value. Reject values out of plausible range.
- Duplicate detection matters for patients, orders and results.

## Indian context

- **ABHA** is the national health ID under ABDM. Linking requires the patient's consent and an approved integration. Do not generate or store ABHA numbers as if they were real until integration is approved.
- **DigiLocker** holds official documents. Pulling a record needs the owner's consent through the DigiLocker partner flow.
- **Telemedicine** is governed by NMC telemedicine guidelines. A registered practitioner must consult; the platform does not replace the consult.
- **Prescriptions** require a registered medical practitioner's identity and registration number. Demo prescriptions must be marked not valid.
- **Pharmacy** dispensing of scheduled drugs requires a valid prescription and a licensed pharmacy.
- **Emergency numbers:** 112 is the national emergency number. 108 is the ambulance service in most states. 102 is patient transport. Check the state or city before showing a number.
- **Clinical standards:** NABH accreditation is a common hospital expectation. Record which standard a feature supports, and do not claim certification.
- **Interoperability:** HL7 FHIR is the standard used by ABDM and many vendors. Map internal models to FHIR resources for exchange.

## Questions to ask before building a clinical feature

- Who acts on this information, and within what time?
- What happens if they do not?
- What is the minimum data they need?
- Who must approve the logic?
- What is the audit record a regulator or a court would want?

## Output format

- Clinical concept and who uses it
- Data model implications
- Safety rules that apply
- Approvals needed and by whom
- What is simulated or demo-only
