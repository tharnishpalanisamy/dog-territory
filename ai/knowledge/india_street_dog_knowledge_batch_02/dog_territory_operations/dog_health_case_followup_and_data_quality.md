---
document_id: IN-DT-OPS-001
title: Dog Health Case Follow-up and Data Quality Standards
category: dog_territory_operations
subcategory: case_management
region: India
source_type: platform_operational_guidance
version: 1.0
review_status: internal_review_required
last_reviewed: 2026-12-24
tags: [Dog-Territory, case-management, follow-up, data-quality, audit]
---

# Dog Health Case Follow-up and Data Quality Standards

## Purpose
Consistent case records help Dog Territory coordinate volunteers, veterinary teams, and local authorities without confusing observations, diagnoses, and completed interventions.

## Separate observation from diagnosis
- **Observation:** what a person directly saw, such as limping, bleeding, coughing, or a visible wound.
- **Suspected condition:** a non-confirmed possibility that should be labelled as suspected.
- **Veterinary diagnosis:** a diagnosis recorded by a qualified veterinarian.
- **Intervention:** an action actually performed, with date, actor, and evidence where available.
- **Outcome:** a follow-up status supported by a later observation or professional record.

Never convert a volunteer's guess into a confirmed diagnosis.

## Recommended case lifecycle
1. Report received.
2. Triage and duplicate check.
3. Assignment to an authorised volunteer/team.
4. Initial observation and safe referral.
5. Veterinary or authority hand-off.
6. Intervention record.
7. Follow-up observation.
8. Closure with a reason and timestamp.

## Data quality rules
- Use stable dog and case identifiers.
- Store event timestamps with timezone information.
- Preserve original observations when records are corrected.
- Record who changed a field and why.
- Use explicit unknown/not-observed values rather than invented estimates.
- Keep location precision limited to what is needed by authorised responders.
- Restrict personal information and sensitive case details by role.

## Suggested follow-up fields
Case ID, dog ID, reporter, assigned team, severity, observed signs, source of information, veterinary facility, referral timestamp, intervention, follow-up due date, follow-up result, closure reason, and audit history.

## RAG and assistant behaviour
When answering from case data, the assistant should state whether information is reported, verified, or unknown. It should not claim that a dog was treated, vaccinated, sterilised, or recovered unless a corresponding verified record exists. Escalate emergencies instead of generating speculative treatment advice.

## References
- Internal Dog Territory data-governance guidance; align with the platform's access-control and audit design.
- WHO, Rabies: https://www.who.int/news-room/fact-sheets/detail/rabies

## Retrieval notes
Use for Dog Territory case workflows, follow-up, data integrity, role-based visibility, and preventing hallucinated status claims. This is platform-specific operational content and should be reviewed against the actual deployed schema and permissions.
