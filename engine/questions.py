def generate_questions(classification, conflicts=None):
    questions = []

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

    for field in classification.get("missing", []):
        question = question_map.get(field)
        if question and question not in questions:
            questions.append(question)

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

    for term in classification.get("unclear", []):
        if term in ("as soon as possible", "asap", "quickly"):
            if "Deadline" in classification.get("missing", []):
                continue

        question = vague_questions.get(term)
        if question and question not in questions:
            questions.append(question)

    for conflict in conflicts or []:
        topic = conflict.get("topic", "requirement")
        question = (
            f"The request contains conflicting statements about {topic}. "
            "Which requirement should be followed?"
        )
        if question not in questions:
            questions.append(question)

    return questions
