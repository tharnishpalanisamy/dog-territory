---
document_id: IN-DT-OPS-002
title: Dog Territory Knowledge Source Quality and AI Answer Policy
category: dog_territory_operations
subcategory: ai_knowledge_governance
region: India
source_type: platform_operational_policy
version: 1.0
review_status: internal_review_required
last_reviewed: 2026-12-24
tags: [RAG, source-quality, AI-safety, citations, knowledge-governance]
---

# Dog Territory Knowledge Source Quality and AI Answer Policy

## Purpose
This document defines how the Dog Territory assistant should use its curated knowledge base. It is platform guidance, not a clinical or legal authority.

## Source priority
When answering, prefer:
1. Current primary legal instruments, court orders, and official government guidance for legal or public-health questions.
2. Official national and international public-health or animal-health guidance for relevant technical questions.
3. Recognised veterinary reference material and professional guidelines.
4. Reviewed internal operational procedures for Dog Territory-specific workflows.
5. Secondary sources only when primary sources are unavailable and the limitation is disclosed.

## Metadata and freshness
Every knowledge document should carry a stable ID, title, category, jurisdiction, source type, version, review status, last-reviewed date, tags, and references. Legal and clinical material should have an assigned reviewer and review interval. Superseded documents should be marked inactive rather than silently overwritten.

## Answer rules
- Ground factual claims in retrieved passages and cite the relevant source/document.
- Distinguish general guidance from India-specific law and local-body procedures.
- State uncertainty when the retrieved context is incomplete, conflicting, outdated, or outside the assistant's scope.
- Never invent a phone number, authority, statute section, clinical diagnosis, medicine, dose, vaccination record, or case outcome.
- Do not treat a volunteer observation as a veterinary diagnosis.
- Do not claim that a report was assigned, a dog was treated, or an authority acted unless verified application data supports it.
- Ask one focused clarification when location, jurisdiction, dog identity, or incident severity changes the answer materially.

## High-risk escalation
For possible rabies exposure in a person, direct the person to immediate wound washing and urgent medical assessment. For a dog with severe trauma, breathing difficulty, collapse, suspected poisoning, or other emergency signs, direct the user to prompt veterinary or emergency responder support. Do not substitute chat advice for emergency services.

## Retrieval and conflict handling
Use metadata filters for jurisdiction and category where appropriate. Prefer newer reviewed primary-source material over older summaries, but do not assume that a newer secondary document overrides a legal instrument. If retrieved sources conflict, disclose the conflict and escalate for human review.

## Auditability
Record the retrieved document IDs, versions, answer timestamp, and escalation path where required by the product's privacy and retention policy. Do not expose internal prompts, secrets, or restricted personal data to end users.

## References
- WHO: https://www.who.int/
- WOAH: https://www.woah.org/
- AWBI: https://www.awbi.gov.in/
- India Code: https://www.indiacode.nic.in/

## Retrieval notes
Use for questions about assistant reliability, RAG source ranking, citations, knowledge freshness, legal/clinical uncertainty, and safe answer behaviour.
