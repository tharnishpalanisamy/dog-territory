from dataclasses import dataclass


@dataclass
class EvaluationExample:
    query: str
    relevant_chunk_ids: set[str]


EVALUATION_DATASET = [
    EvaluationExample(
        query="How should an injured street dog be handled?",
        relevant_chunk_ids={
            "8cc6818d-f6f6-4744-8bf5-ffe524d5cc7d",
        },
    ),
    EvaluationExample(
        query="What are the vaccination requirements for dogs?",
        relevant_chunk_ids={
            "58085b2c-09a4-410b-af20-b613285cec0e",
        },
    ),
    EvaluationExample(
        query="How can a user report a street dog?",
        relevant_chunk_ids={
            "95b9cf9d-7b61-48e8-b38a-fac064f75f09",
        },
    ),
]
