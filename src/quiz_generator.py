import random
import re

from src.preprocessing import clean_text


MIN_WORDS = 5
MAX_WORDS = 35


def normalize_text(text):
    """Nettoie une phrase."""

    text = text.strip().lstrip("\ufeff")
    text = re.sub(r"\s+", " ", text)

    return text.strip(" \t\n.,;:-")


def extract_facts(text):
    """Extrait les phrases informatives du document."""

    text = clean_text(text)
    text = text.replace("\ufeff", "")

    elements = re.split(r"(?<=[.!?])\s+|\n+", text)

    facts = []
    seen = set()

    for element in elements:

        sentence = normalize_text(element)

        if not sentence:
            continue

        words = sentence.split()

        if len(words) < MIN_WORDS or len(words) > MAX_WORDS:
            continue

        normalized = sentence.lower()

        if normalized in seen:
            continue

        # Éliminer les phrases qui ne contiennent pas d'information utile.
        if len(set(words)) < 3:
            continue

        seen.add(normalized)

        facts.append(sentence)

    return facts


def generate_quiz(document_text, num_questions=5):
    """
    Génère des QCM à partir des phrases du document.

    Les mauvaises réponses proviennent également du document.
    """

    if not isinstance(document_text, str) or not document_text.strip():
        raise ValueError("Le document est vide.")

    if not isinstance(num_questions, int) or num_questions <= 0:
        raise ValueError("Le nombre de questions doit être positif.")

    if num_questions > 20:
        raise ValueError("Le nombre maximum de questions est 20.")

    facts = extract_facts(document_text)

    # Il faut au minimum quatre phrases pour construire un QCM.
    if len(facts) < 4:
        return []

    quiz = []

    random.shuffle(facts)

    used_answers = set()

    for fact in facts:

        if len(quiz) >= num_questions:
            break

        if fact.lower() in used_answers:
            continue

        # Les distracteurs proviennent d'autres phrases du document.
        candidates = [
            sentence
            for sentence in facts
            if sentence.lower() != fact.lower()
            and sentence.lower() not in used_answers
        ]

        if len(candidates) < 3:
            continue

        distractors = random.sample(candidates, 3)

        correct_answer = fact

        options = distractors + [correct_answer]

        random.shuffle(options)

        quiz.append({
            "question": (
                "Parmi les propositions suivantes, "
                "laquelle correspond à une information du document ?"
            ),
            "options": options,
            "answer": correct_answer,
            "correct_answer": correct_answer,
            "correct_index": options.index(correct_answer),
            "explanation": (
                "Cette information est extraite directement du document."
            )
        })

        used_answers.add(fact.lower())

    return quiz