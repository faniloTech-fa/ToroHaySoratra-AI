import re


def clean_text(text):
    """
    Nettoie le texte extrait d'un document.
    """

    if not isinstance(text, str):
        raise TypeError("Le contenu doit être une chaîne de caractères.")

    # Normaliser les retours à la ligne
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Supprimer les caractères de contrôle inutiles
    text = re.sub(r"[^\S\n]+", " ", text)

    # Supprimer les espaces autour des lignes
    lines = [line.strip() for line in text.split("\n")]

    # Supprimer les lignes vides répétitives
    text = "\n".join(line for line in lines if line)

    return text.strip()


def split_text(text, chunk_size=500, overlap=50):
    """
    Découpe un texte en petits passages.

    chunk_size : nombre approximatif de mots par passage.
    overlap : nombre de mots répétés entre deux passages.
    """

    if not isinstance(text, str):
        raise TypeError("Le texte doit être une chaîne de caractères.")

    if chunk_size <= 0:
        raise ValueError("chunk_size doit être supérieur à zéro.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap doit être positif et inférieur à chunk_size.")

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks