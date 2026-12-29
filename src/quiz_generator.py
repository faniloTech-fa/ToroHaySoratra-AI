import random
import re

from src.preprocessing import clean_text


def extract_facts(text):
    """
    Extrait des informations et construit des questions
    à partir de structures de phrases reconnues.
    """

    sentences = re.split(r"(?<=[.!?])\s+", text)

    facts = []

    for sentence in sentences:
        sentence = sentence.strip()

        if len(sentence.split()) < 6:
            continue

        fact = None

        # Règle 1 : Sujet + utilise + complément
        match = re.match(
            r"^(.+?)\s+utilise\s+(.+)$",
            sentence,
            re.IGNORECASE
        )

        if match:
            subject = match.group(1).strip()
            answer = match.group(2).strip()

            if subject.lower() == "elle":
                question = "Qu'utilise-t-elle ?"
            elif subject.lower() == "il":
                question = "Qu'utilise-t-il ?"
            else:
                question = f"Qu'est-ce que {subject} utilise ?"

            fact = {
                "question": question,
                "answer": answer,
                "explanation": sentence
            }

        # Règle 2 : Sujet + sont utilisées dans + lieu
        if fact is None:
            match = re.match(
                r"^(.+?)\s+sont utilisées dans les?\s+(.+)$",
                sentence,
                re.IGNORECASE
            )

            if match:
                subject = match.group(1).strip()
                answer = match.group(2).strip()

                question = (
                    f"Où {subject.lower()} sont-elles utilisées ?"
                )

                fact = {
                    "question": question,
                    "answer": answer,
                    "explanation": sentence
                }

        # Règle 3 : Sujet + facilite + complément
        if fact is None:
            match = re.match(
                r"^(.+?)\s+facilite\s+(.+)$",
                sentence,
                re.IGNORECASE
            )

            if match:
                subject = match.group(1).strip()
                answer = match.group(2).strip()

                question = f"Que facilite {subject.lower()} ?"

                fact = {
                    "question": question,
                    "answer": answer,
                    "explanation": sentence
                }

        # Règle 4 : Sujet + est + définition
        if fact is None:
            match = re.match(
                r"^(.+?)\s+est\s+(.+)$",
                sentence,
                re.IGNORECASE
            )

            if match:
                subject = match.group(1).strip()
                answer = match.group(2).strip()

                question = (
                    f"Comment peut-on définir {subject.lower()} ?"
                )

                fact = {
                    "question": question,
                    "answer": answer,
                    "explanation": sentence
                }

        if fact is not None:
            if not any(
                existing["answer"].lower() == fact["answer"].lower()
                for existing in facts
            ):
                facts.append(fact)

    return facts


def generate_quiz(document_text, num_questions=5):
    """
    Génère des QCM à partir des informations du document.

    Chaque QCM contient :
    - Une question
    - Quatre propositions
    - Une seule bonne réponse
    - Une explication
    """

    if not isinstance(document_text, str) or not document_text.strip():
        raise ValueError("Le document est vide.")

    if not isinstance(num_questions, int) or num_questions <= 0:
        raise ValueError("num_questions doit être positif.")

    text = clean_text(document_text)

    # Extraction des informations
    facts = extract_facts(text)

    if len(facts) < 4:
        return []

    quiz = []

    random.shuffle(facts)

    for fact in facts:

        if len(quiz) >= num_questions:
            break

        correct_answer = fact["answer"]

        # Sélection des mauvaises réponses
        distractors = [
            other["answer"]
            for other in facts
            if other["answer"].lower() != correct_answer.lower()
        ]

        if len(distractors) < 3:
            continue

        selected_distractors = random.sample(distractors, 3)

        # Création des quatre propositions
        options = [correct_answer] + selected_distractors

        random.shuffle(options)

        correct_index = options.index(correct_answer)

        quiz.append({
            "question": fact["question"],
            "options": options,
            "correct_answer": correct_answer,
            "correct_index": correct_index,
            "explanation": fact["explanation"]
        })

    return quiz