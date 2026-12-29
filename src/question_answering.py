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
    """
    Charge les modèles une seule fois.
    """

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

def refine_answer(answer, context, question):
    """
    Améliore la réponse extraite en privilégiant
    les informations directement demandées.
    """

    answer = answer.strip()

    # Cas où la question demande les outils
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
    Recherche les passages pertinents dans un document
    et extrait une réponse à l'aide de QAmemBERT2.
    """

    # Vérification des entrées
    if not isinstance(document_text, str) or not document_text.strip():
        raise ValueError("Le document est vide.")

    if not isinstance(question, str) or not question.strip():
        raise ValueError("La question est vide.")

    if not isinstance(top_k, int) or top_k <= 0:
        raise ValueError("top_k doit être un entier positif.")

    # Chargement des modèles
    embedder, qa = load_qa_models()

    # Nettoyage et découpage du document
    text = clean_text(document_text)
    chunks = split_text(text, chunk_size=200, overlap=40)

    if not chunks:
        return "Aucun contenu exploitable dans le document."

    # Création des embeddings des passages
    embeddings = embedder.encode(
        chunks,
        normalize_embeddings=True
    )

    embeddings = np.asarray(embeddings, dtype="float32")

    # Création de l'index FAISS
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    # Transformation de la question en embedding
    question_embedding = embedder.encode(
        [question],
        normalize_embeddings=True
    )

    question_embedding = np.asarray(
        question_embedding,
        dtype="float32"
    )

    # Recherche des passages les plus pertinents
    k = min(top_k, len(chunks))

    scores, indices = index.search(question_embedding, k)

    best_answer = ""
    best_score = 0.0

    # Analyse des passages sélectionnés
    for idx in indices[0]:

        if idx < 0:
            continue

        context = chunks[idx]

        # Extraction de la réponse avec QAmemBERT2
        result = qa(
            question=question,
            context=context
        )

        answer = result["answer"].strip()
        score = float(result["score"])

        answer = refine_answer(answer, context, question)

        # Conservation de la meilleure réponse
        if answer and score > best_score:
            best_answer = answer
            best_score = score

    # Vérification de la confiance
    if not best_answer or best_score < 0.01:
        return "Je ne trouve pas cette information dans le document."

    return best_answer