from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pathlib import Path
import tempfile
import os

from src.document_loader import load_document
from src.language_detector import detect_language
from src.preprocessing import clean_text
from src.summarizer import summarize_text
from src.question_answering import answer_question
from src.quiz_generator import generate_quiz

app = FastAPI(
    title="ToroHaySoratra AI API",
    description="API pour analyser et exploiter des documents avec l'intelligence artificielle.",
    version="1.0.0"
)

# Configuration CORS
origins = [
    # Développement local
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",

    # Production - Hugging Face
    "https://hery-fanilo-torohaysoratra-ai-frontend.static.hf.space",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


class SummaryRequest(BaseModel):
    text: str

class QuestionRequest(BaseModel):
    text: str
    question: str
    top_k: int = 3

class QuizRequest(BaseModel):
    text: str
    num_questions: int = 5

@app.get("/")
def home():
    return {
        "message": "Bienvenue sur ToroHaySoratra AI API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "ToroHaySoratra AI"
    }


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Format non supporté. Utilisez PDF ou TXT."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Le fichier est vide."
        )

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Le fichier dépasse la limite de 10 Mo."
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        text = load_document(temp_path)
        cleaned_text = clean_text(text)
        language = detect_language(cleaned_text)

        return {
            "filename": filename,
            "language": language,
            "text": cleaned_text,
            "word_count": len(cleaned_text.split()),
            "character_count": len(cleaned_text)
        }

    except (ValueError, FileNotFoundError) as error:
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Une erreur est survenue pendant le traitement du document."
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.post("/documents/summarize")
def summarize_document(request: SummaryRequest):

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Le texte ne doit pas être vide."
        )

    try:
        language = detect_language(request.text)

        if language["code"] != "fr":
            raise HTTPException(
                status_code=400,
                detail="Le modèle de résumé actuel prend uniquement en charge le français."
            )

        summary = summarize_text(request.text)

        return {
            "language": language,
            "summary": summary,
            "original_word_count": len(request.text.split()),
            "summary_word_count": len(summary.split())
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur pendant la génération du résumé : {str(error)}"
        )


@app.post("/documents/ask")
def ask_question(request: QuestionRequest):

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Le contenu du document ne doit pas être vide."
        )

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="La question ne doit pas être vide."
        )

    if request.top_k <= 0:
        raise HTTPException(
            status_code=400,
            detail="top_k doit être un entier positif."
        )

    try:
        language = detect_language(request.text)

        answer = answer_question(
            document_text=request.text,
            question=request.question,
            top_k=request.top_k
        )

        return {
            "language": language,
            "question": request.question,
            "answer": answer,
            "document_word_count": len(request.text.split())
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur pendant la recherche de réponse : {str(error)}"
        )

@app.post("/documents/quiz")
def generate_document_quiz(request: QuizRequest):

    if not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="Le contenu du document ne doit pas être vide."
        )

    if request.num_questions <= 0:
        raise HTTPException(
            status_code=400,
            detail="Le nombre de questions doit être positif."
        )

    if request.num_questions > 20:
        raise HTTPException(
            status_code=400,
            detail="Le nombre maximal de questions est de 20."
        )

    try:
        language = detect_language(request.text)

        quiz = generate_quiz(
            document_text=request.text,
            num_questions=request.num_questions
        )

        return {
            "language": language,
            "questions_requested": request.num_questions,
            "questions_generated": len(quiz),
            "quiz": quiz
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur pendant la génération du QCM : {str(error)}"
        )