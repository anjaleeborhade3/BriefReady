def generate_prioritized_questions(classification, conflicts=None):
    questions = []
    seen = set()

    question_map = {
        "Budget": "What is the approved project budget?",
        "Target Audience": "Who is the target audience for this project?",
        "Deadline": "What is the exact project deadline?",
        "Page Count": "How many pages should the website have?",
        "Technology": "Is there a preferred technology or platform?",
        "Login Requirement": "Should users be able to log in?",
        "Project Type": (
            "What type of project is required "
            "(website, web application, mobile app, or another platform)?"
        ),
    }

    vague_questions = {
        "modern": "What does 'modern' mean for this project?",
        "simple": "Which parts should be simple?",
        "attractive": "Can you share a design reference?",
        "beautiful": "Can you share a visual design reference?",
        "user-friendly": "What usability requirements are expected?",
        "easy to use": "Which tasks should users be able to complete easily?",
        "professional": "What style or design reference should be followed?",
        "as soon as possible": "What is the exact required delivery date?",
        "asap": "What is the exact required delivery date?",
        "quickly": "What is the expected project timeline?",
    }

    conflict_topics = set()

    for conflict in conflicts or []:
        topic = conflict.get("topic", "Requirement")
        conflict_topics.add(topic)

        question = (
            f"The request contains conflicting statements about {topic}. "
            "Which requirement should be followed?"
        )

        key = question.casefold()
        if key not in seen:
            questions.append({
                "question": question,
                "priority": "High",
                "topic": topic,
                "reason": "Conflicting requirements need client confirmation.",
            })
            seen.add(key)

    field_topic_map = {
        "Login Requirement": "Login",
    }

    for field in classification.get("missing", []):
        topic = field_topic_map.get(field, field)

        if topic in conflict_topics:
            continue

        question = question_map.get(field)
        if not question:
            continue

        key = question.casefold()
        if key in seen:
            continue

        priority = (
            "High"
            if field in {
                "Budget", "Deadline", "Technology",
                "Page Count", "Project Type",
            }
            else "Medium"
        )

        questions.append({
            "question": question,
            "priority": priority,
            "topic": field,
            "reason": "Important project information is not confirmed.",
        })
        seen.add(key)

    for term in classification.get("unclear", []):
        question = vague_questions.get(str(term).lower())
        if not question:
            continue

        if str(term).lower() in {
            "as soon as possible", "asap", "quickly"
        } and (
            "Deadline" in classification.get("missing", [])
            or "Deadline" in conflict_topics
        ):
            continue

        key = question.casefold()
        if key in seen:
            continue

        questions.append({
            "question": question,
            "priority": "Medium",
            "topic": "Ambiguous wording",
            "reason": "The client's wording needs a clearer explanation.",
        })
        seen.add(key)

    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    questions.sort(
        key=lambda item: priority_order[item["priority"]]
    )

    return questions


def generate_questions(classification, conflicts=None):
    return [
        item["question"]
        for item in generate_prioritized_questions(
            classification, conflicts
        )
    ]
