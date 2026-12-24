# Dog Territory Knowledge Base — Batch 2

This folder is a **separate additive batch**. It does not modify or replace the already-ingested `india_street_dog_knowledge/` folder.

## Folder layout

```text
knowledge_base/
└── india_street_dog_knowledge_batch_02/
    ├── veterinary/
    ├── animal_birth_control/
    ├── population_management/
    ├── community_guidance/
    ├── animal_behaviour/
    └── dog_territory_operations/
```

## Ingestion notes
- Ingest this folder as a new batch using the existing ingestion pipeline.
- Do not re-ingest Batch 1 merely because Batch 2 is added.
- Keep `document_id` stable for idempotent updates.
- If your ingestion pipeline scans a configured root recursively, point it at this new folder or use a batch-specific path/filter.
- Validate frontmatter and source URLs before production ingestion.
- All documents are marked `review_required`, `legal_review_required`, or `internal_review_required`; they are drafts for expert review, not authoritative clinical or legal instructions.

## Contents
12 Markdown documents across veterinary care, ABC operations, population management, community guidance, animal behaviour, and Dog Territory case operations.

## Important legal update
The AWBI guidelines page lists a 27 November 2025 SOP issued in compliance with Supreme Court directions dated 7 November 2025. Legal/ABC documents in this batch intentionally direct reviewers to check the latest official instruments and local directions before operational use.
