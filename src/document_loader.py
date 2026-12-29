from pathlib import Path
from pypdf import PdfReader
from src.language_detector import detect_language


def load_document(file_path):
    """
    Charge un document PDF ou TXT et extrait son contenu.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError("Le fichier n'existe pas.")

    extension = path.suffix.lower()

    # Lecture d'un fichier PDF
    if extension == ".pdf":
        reader = PdfReader(str(path))

        if reader.is_encrypted:
            raise ValueError("Ce PDF est protégé par un mot de passe.")

        text = ""

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    # Lecture d'un fichier TXT
    elif extension == ".txt":
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = path.read_text(encoding="latin-1")

    else:
        raise ValueError("Format non supporté. Utilisez PDF ou TXT.")

    # Vérifier le contenu extrait
    text = text.strip()

    if not text:
        raise ValueError(
            "Aucun texte trouvé dans le document. "
            "Le PDF est peut-être un document scanné."
        )

    return text


def load_document_with_language(file_path):
    """
    Charge un document et détecte automatiquement sa langue.
    """

    text = load_document(file_path)
    language = detect_language(text)

    return {
        "text": text,
        "language": language
    }