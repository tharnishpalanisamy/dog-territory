# Dog Territory Knowledge Base — Batch 3

This is a separate additive folder. It does not modify Batch 1 or Batch 2.

## Layout

```text
knowledge_base/
└── india_street_dog_knowledge_batch_03/
    ├── laws_and_regulations/
    ├── rescue_and_emergency/
    ├── volunteer_guidelines/
    └── animal_welfare/
```

## Ingestion
- Ingest this folder as Batch 3 only.
- Do not re-ingest Batch 1 or Batch 2 just because this folder is added.
- Use stable `document_id` values for idempotent ingestion and updates.
- Review all documents before production use. Legal documents require legal review; clinical/emergency documents require veterinary/public-health review.
- Verify official links, local authority contacts, and current rules at the time of deployment.

## Important limitation
These documents are operational knowledge drafts, not legal advice or veterinary diagnosis/treatment protocols. In particular, Tamil Nadu and Coimbatore reporting pathways are intentionally described without unverified phone numbers or guaranteed response times.
