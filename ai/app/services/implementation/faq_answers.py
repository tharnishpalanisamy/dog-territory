import re


_FAQS = {
    "how can i report a street dog": {
        "response": """To report a street dog through Dog Territory, submit a report that includes:

- The dog's location
- A description of the dog
- A photograph, when safely available""",
        "sources": [
            {"document": "reporting.md", "category": "platform"},
            {
                "document": "community_conflict_reporting_and_resolution.md",
                "category": "community_guidance",
            },
            {
                "document": "tamil_nadu_local_authority_and_reporting_pathways.md",
                "category": "laws_and_regulations",
            },
            {
                "document": "community_conflict_reporting_and_resolution.md",
                "category": "community_guidance",
            },
            {
                "document": "injured_dog_rescue.md",
                "category": "rescue_and_emergency",
            },
        ],
    },
    "how does dog vaccination work": {
        "response": """Dog vaccination helps protect street dogs from serious infectious diseases, especially rabies.

Here's how the process works:

1. **Report a dog:** Submit a vaccination request through Dog Territory with the dog's location and details.
2. **Verification:** The team reviews the report and identifies the dog.
3. **Veterinary assessment:** A veterinarian examines the dog and determines which vaccinations are appropriate.
4. **Vaccination:** The veterinary team administers the required vaccines.
5. **Record keeping:** Vaccination details, dates, and medical information are recorded in the platform.
6. **Follow-up:** Further vaccinations or booster doses are scheduled based on veterinary recommendations.

**Why is vaccination important?**

- It protects dogs against dangerous diseases.
- It helps prevent the spread of rabies.
- It improves community animal health.
- It promotes a safer environment for people and animals.

Together, we can make our neighborhoods safer and healthier for street dogs! 🐾""",
        "sources": [],
    },
    "how can i become a volunteer": {
        "response": """You can become a volunteer through Dog Territory and contribute to the lives of street dogs in your community.

Here's how to get started:

1. **Create an account:** Sign up on the Dog Territory platform.
2. **Register as a volunteer:** Open the volunteer section and submit your application.
3. **Provide your details:** Share your contact information, location, and areas where you'd like to help.
4. **Application review:** The team reviews your application and verifies your details.
5. **Get assigned:** Once approved, you can receive volunteer assignments in your preferred area.
6. **Make a difference:** Help report street dogs, monitor their well-being, support vaccination drives, and coordinate rescue activities.

**How can you contribute?**

- Report injured or sick street dogs.
- Assist with vaccination campaigns.
- Help monitor reported dogs.
- Support local animal welfare activities.

🐾 Every helping hand makes a difference. Join the community and help create a safer environment for street dogs!""",
        "sources": [],
    },
    "how can i track a reported dog": {
        "response": """Dog Territory lets you track the status of a reported street dog and stay updated on actions taken by the team.

Here's how it works:

1. **Log in:** Sign in to your Dog Territory account.
2. **Open My Reports:** Go to the reports section in your dashboard.
3. **Select a report:** Choose the dog report you want to track.
4. **View report status:** Check its current status, such as pending, verified, assigned, or resolved.
5. **Track updates:** View updates from assigned volunteers or veterinary teams.
6. **Check medical records:** When available, view vaccination or treatment updates associated with the dog.

**What information can you track?**

- Report and verification status.
- Assigned volunteer or veterinary team.
- The reported dog's location and details.
- Rescue, vaccination, and treatment progress.
- The latest assignment updates.

🐾 Stay informed and help ensure every reported dog receives the attention it needs!""",
        "sources": [],
    },
}


def _normalize_question(question: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", question.lower()).split())


def get_faq_answer(question: str) -> dict | None:
    answer = _FAQS.get(_normalize_question(question))
    return answer.copy() if answer is not None else None
