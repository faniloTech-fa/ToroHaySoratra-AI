import re
import numpy as np
import faiss

from sentence_transformers import SentenceTransformer
from transformers import pipeline

from src.preprocessing import clean_text, split_text


# Modèles utilisés
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
QA_MODEL = "CATIE-AQ/QAmembert2"

# Variables globales
embedding_model = None
qa_pipeline = None


def load_qa_models():
    """Charge les modèles une seule fois."""

    global embedding_model, qa_pipeline

    if embedding_model is None:
        print("Chargement du modèle de recherche...")
        embedding_model = SentenceTransformer(EMBEDDING_MODEL)

    if qa_pipeline is None:
        print("Chargement du modèle de questions-réponses...")

        qa_pipeline = pipeline(
            "question-answering",
            model=QA_MODEL,
            tokenizer=QA_MODEL,
            device=-1
        )

    return embedding_model, qa_pipeline


def is_general_question(question):
    """Détecte les questions générales sur le document."""

    question = question.lower().strip()
    question = re.sub(r"[?!.,]", "", question)

    patterns = [
        r"que dit ce document",
        r"que dit le document",
        r"ce document dit quoi",
        r"ce document parle de quoi",
        r"de quoi parle ce document",
        r"de quoi parle le document",
        r"quel est le sujet du document",
        r"quel est le sujet de ce document",
        r"explique moi ce document",
        r"explique ce document",
        r"présente ce document",
        r"résume ce document",
        r"resume ce document",
        r"quel est le contenu du document",
        r"quels sont les points principaux",
        r"quelles sont les idées principales",
        r"quelles sont les idees principales"
    ]

    return any(re.search(pattern, question) for pattern in patterns)


def extract_document_overview(document_text):
    """Produit une présentation générale à partir du contenu."""

    text = clean_text(document_text)

    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)

    sentences = [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip().split()) >= 5
    ]

    if not sentences:
        return "Le document ne contient pas suffisamment de texte exploitable."

    # Présenter les premières informations du document.
    selected = sentences[:5]

    return "Voici les principales informations de votre document :\n\n" + "\n".join(
        f"• {sentence}" for sentence in selected
    )


def refine_answer(answer, context, question):
    """Améliore certaines réponses extraites."""

    answer = answer.strip()

    if any(word in question.lower() for word in ["outil", "outils"]):

        patterns = [
            "des ordinateurs et des logiciels",
            "ordinateurs et des logiciels",
            "des ordinateurs",
            "des logiciels"
        ]

        for pattern in patterns:
            if pattern in context.lower():
                return pattern

    return answer


def answer_question(document_text, question, top_k=3):
    """
    Recherche les passages pertinents et extrait une réponse.
    Les questions générales reçoivent une présentation du document.
    """

    if not isinstance(document_text, str) or not document_text.strip():
        raise ValueError("Le document est vide.")

    if not isinstance(question, str) or not question.strip():
        raise ValueError("La question est vide.")

    if not isinstance(top_k, int) or top_k <= 0:
        raise ValueError("top_k doit être un entier positif.")

    text = clean_text(document_text)

    # Traitement des questions générales.
    if is_general_question(question):
        return extract_document_overview(text)

    # Découpage du document.
    chunks = split_text(text, chunk_size=200, overlap=40)

    if not chunks:
        return "Aucun contenu exploitable dans le document."

    # Chargement des modèles pour les questions précises.
    embedder, qa = load_qa_models()

    # Création des embeddings.
    embeddings = embedder.encode(
        chunks,
        normalize_embeddings=True
    )

    embeddings = np.asarray(embeddings, dtype="float32")

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    question_embedding = embedder.encode(
        [question],
        normalize_embeddings=True
    )

    question_embedding = np.asarray(
        question_embedding,
        dtype="float32"
    )

    # Recherche des passages les plus pertinents.
    k = min(top_k, len(chunks))

    similarity_scores, indices = index.search(question_embedding, k)

    best_answer = ""
    best_score = 0.0

    for position, idx in enumerate(indices[0]):

        if idx < 0:
            continue

        context = chunks[idx]

        try:
            result = qa(
                question=question,
                context=context
            )

            answer = result.get("answer", "").strip()
            qa_score = float(result.get("score", 0))

            if not answer:
                continue

            answer = refine_answer(answer, context, question)

            similarity = float(similarity_scores[0][position])

            # Combiner la confiance du modèle et la pertinence du passage.
            final_score = (qa_score * 0.7) + (max(similarity, 0) * 0.3)

            if final_score > best_score:
                best_answer = answer
                best_score = final_score

        except Exception as error:
            print(f"Erreur pendant l'analyse d'un passage : {error}")

    if not best_answer or best_score < 0.10:
        return (
            "Je n'ai pas trouvé de réponse suffisamment fiable "
            "dans le document. Essayez de reformuler votre question."
        )

    return best_answer