from py3langid.langid import classify


SUPPORTED_LANGUAGES = {
    "fr": "Français",
    "en": "English",
    "mg": "Malagasy"
}


def detect_language(text):
    """
    Détecte automatiquement la langue d'un texte.

    Langues prises en charge :
    - Français
    - Anglais
    - Malagasy
    """

    if not isinstance(text, str):
        raise TypeError("Le texte doit être une chaîne de caractères.")

    if not text.strip():
        raise ValueError("Le texte est vide.")

    # Détection de la langue
    language_code, score = classify(text)

    # Identification du nom de la langue
    language_name = SUPPORTED_LANGUAGES.get(
        language_code,
        "Langue non prise en charge"
    )

    return {
        "code": language_code,
        "name": language_name,
        "score": score,
        "supported": language_code in SUPPORTED_LANGUAGES
    }