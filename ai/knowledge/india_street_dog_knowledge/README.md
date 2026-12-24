# Dog Territory RAG Knowledge Base — Batch 1

This folder contains 12 source-grounded Markdown knowledge documents prepared for the existing Dog Territory RAG ingestion pipeline.

## Documents

- `canine_health_overview.md`
- `common_canine_diseases.md`
- `rabies_in_dogs.md`
- `canine_vaccination.md`
- `veterinary_first_aid.md`
- `animal_birth_control_rules_2023.md`
- `abc_programme_implementation.md`
- `street_dog_population_management.md`
- `prevention_of_cruelty_to_animals_act.md`
- `awbi_roles_and_responsibilities.md`
- `injured_dog_rescue.md`
- `dog_bite_incident_response.md`

## Important status

These are curated first drafts, not final clinical or legal approvals. The frontmatter uses `status: review_required` (or `legal_review_required`) deliberately. Before production ingestion:

1. Have veterinary content reviewed by a registered veterinarian familiar with Indian practice.
2. Have legal summaries checked against current authenticated legislation, AWBI materials and applicable court directions.
3. Re-check official source URLs and updates, especially the AWBI SOP dated 27 November 2025 and later developments.
4. Add a source registry and, where possible, exact page/section citations for each material claim.
5. Run retrieval tests against realistic user questions and inspect retrieved chunks.

## Ingestion notes

- Markdown frontmatter is YAML.
- Documents use stable `document_id` values.
- Headings are designed to provide semantic chunk boundaries.
- Keep each document intact as the source unit and preserve metadata when chunking.
- Do not strip references during ingestion.
- Do not treat legal or medical content as a substitute for professional advice.

## Source hierarchy

Primary Indian legislation and official government material should control statements about Indian legal obligations. WHO/WOAH/WSAVA and veterinary references provide public-health or professional guidance, but do not automatically create Indian legal duties.
