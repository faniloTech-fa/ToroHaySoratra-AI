import random
import re

from src.preprocessing import clean_text


# Nombre maximal de mots pour une réponse
MAX_ANSWER_WORDS = 25


def normalize_text(text):
    """Nettoie et normalise une information."""

    text = text.strip().lstrip("\ufeff")
    text = re.sub(r"\s+", " ", text)
    return text.strip(" \t\n.,;:-")


def is_valid_answer(answer):
    """Vérifie si une réponse est exploitable."""

    if not answer:
        return False

    words = answer.split()

    if len(words) < 1 or len(words) > MAX_ANSWER_WORDS:
        return False

    if len(answer) < 2:
        return False

    return True


def add_fact(facts, question, answer, explanation, category):
    """Ajoute une information sans doublon."""

    answer = normalize_text(answer)
    explanation = normalize_text(explanation)

    if not is_valid_answer(answer):
        return

    if any(
        fact["answer"].lower() == answer.lower()
        and fact["category"] == category
        for fact in facts
    ):
        return

    facts.append({
        "question": question,
        "answer": answer,
        "explanation": explanation,
        "category": category
    })


def extract_facts(text):
    """
    Extrait des informations exploitables.

    Reconnaît notamment :
    - Les définitions
    - Les utilisations
    - Les fonctions
    - Les compétences
    - Les niveaux de langue
    - Les formations
    """

    facts = []

    text = text.replace("\ufeff", "")

    # Séparation des phrases et des lignes
    elements = re.split(r"[\n.!?]+", text)

    for element in elements:

        element = normalize_text(element)

        if not element:
            continue

        words = element.split()

        if len(words) < 3:
            continue

        # 1. Formation et diplôme avec année
        match = re.match(
            r"^((?:19|20)\d{2})\s*[-–]\s*((?:19|20)\d{2})\s+(.+)$",
            element
        )

        if match:

            year = match.group(1) + " - " + match.group(2)
            diploma = match.group(3)

            add_fact(
                facts,
                f"Quelle formation est associée à la période {year} ?",
                diploma,
                element,
                "formation"
            )

            continue

        # 2. Compétences et informations structurées
        match = re.match(
            r"^(Langues|Programmation|Bureautique|Techniques|"
            r"Pédagogiques|Informatiques)\s*:\s*(.+)$",
            element,
            re.IGNORECASE
        )

        if match:

            category_name = match.group(1)
            answer = match.group(2)

            add_fact(
                facts,
                f"Quelles informations sont indiquées dans la catégorie {category_name} ?",
                answer,
                element,
                category_name.lower()
            )

            continue

        # 3. Niveau linguistique
        match = re.match(
            r"^(Français|Anglais|Malgache)\s*:\s*(.+)$",
            element,
            re.IGNORECASE
        )

        if match:

            language = match.group(1)
            level = match.group(2)

            add_fact(
                facts,
                f"Quel niveau est indiqué pour la langue {language} ?",
                level,
                element,
                "niveau_langue"
            )

            continue

        # 4. Sujet + utilise + complément
        match = re.match(
            r"^(.+?)\s+utilise\s+(.+)$",
            element,
            re.IGNORECASE
        )

        if match:

            subject = match.group(1)
            answer = match.group(2)

            add_fact(
                facts,
                f"Qu'est-ce que {subject} utilise ?",
                answer,
                element,
                "utilisation"
            )

            continue

        # 5. Sujet + est + définition
        match = re.match(
            r"^(.+?)\s+est\s+(.+)$",
            element,
            re.IGNORECASE
        )

        if match:

            subject = match.group(1)
            answer = match.group(2)

            add_fact(
                facts,
                f"Comment peut-on définir {subject} ?",
                answer,
                element,
                "definition"
            )

            continue

        # 6. Sujet + permet + complément
        match = re.match(
            r"^(.+?)\s+permet\s+(.+)$",
            element,
            re.IGNORECASE
        )

        if match:

            subject = match.group(1)
            answer = match.group(2)

            add_fact(
                facts,
                f"Que permet {subject} ?",
                answer,
                element,
                "fonction"
            )

            continue

    return facts


def generate_quiz(document_text, num_questions=5):
    """
    Génère des QCM à partir des informations du document.

    Les distracteurs proviennent d'informations de même catégorie.
    Aucune réponse artificielle n'est ajoutée.
    """

    if not isinstance(document_text, str) or not document_text.strip():
        raise ValueError("Le document est vide.")

    if not isinstance(num_questions, int) or num_questions <= 0:
        raise ValueError("Le nombre de questions doit être positif.")

    text = clean_text(document_text)

    facts = extract_facts(text)

    if len(facts) < 4:
        return []

    # Regrouper les informations par catégorie
    categories = {}

    for fact in facts:

        category = fact["category"]

        categories.setdefault(category, []).append(fact)

    quiz = []

    random.shuffle(facts)

    used_questions = set()

    for fact in facts:

        if len(quiz) >= num_questions:
            break

        question = fact["question"]

        if question.lower() in used_questions:
            continue

        # Chercher des réponses de la même catégorie
        candidates = [
            other["answer"]
            for other in categories[fact["category"]]
            if other["answer"].lower() != fact["answer"].lower()
        ]

        # Éliminer les doublons
        candidates = list({
            answer.lower(): answer
            for answer in candidates
        }.values())

        # Il faut trois mauvaises réponses différentes
        if len(candidates) < 3:
            continue

        distractors = random.sample(candidates, 3)

        correct_answer = fact["answer"]

        options = distractors + [correct_answer]

        random.shuffle(options)

        quiz.append({
            "question": question,
            "options": options,
            "correct_answer": correct_answer,
            "correct_index": options.index(correct_answer),
            "explanation": fact["explanation"]
        })

        used_questions.add(question.lower())

    return quiz