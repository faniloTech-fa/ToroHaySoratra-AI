import gradio as gr
import json
import traceback

from src.document_loader import load_document_with_language
from src.language_detector import detect_language
from src.preprocessing import clean_text
from src.summarizer import summarize_text
from src.question_answering import answer_question
from src.quiz_generator import generate_quiz


# ==========================================
# CONFIGURATION
# ==========================================

PROJECT_NAME = "ToroHaySoratra-AI"

LANGUAGES = {
    "Automatique": None,
    "Français": "fr",
    "English": "en",
    "Malagasy": "mg"
}


# ==========================================
# 1. CHARGEMENT DU DOCUMENT
# ==========================================

def process_document(file_path, selected_language):

    if file_path is None:
        return None, "", "Veuillez importer un document."

    try:
        # Extraction du texte et détection automatique
        result = load_document_with_language(file_path)

        text = clean_text(result["text"])

        detected = result["language"]

        # Choix de la langue
        if selected_language == "Automatique":
            language_code = detected["code"]
            language_name = detected["name"]
        else:
            language_code = LANGUAGES[selected_language]

            language_names = {
                "fr": "Français",
                "en": "English",
                "mg": "Malagasy"
            }

            language_name = language_names[language_code]

        status = f"""
### Document chargé avec succès !

- **Langue détectée automatiquement :** {detected['name']}
- **Code détecté :** {detected['code']}
- **Langue sélectionnée :** {language_name}
- **Nombre de caractères :** {len(text)}
- **Nombre de mots :** {len(text.split())}

"""

        if not detected["supported"]:
            status += "\n⚠️ La langue détectée n'est pas prise en charge officiellement."

        if language_code != "fr":
            status += (
                "\n\n⚠️ Les modèles actuels de résumé, QA et QCM "
                "sont principalement adaptés au français. "
                "Les résultats dans cette langue restent expérimentaux."
            )

        document_data = {
            "text": text,
            "language": language_code,
            "detected_language": detected["code"]
        }

        return document_data, text, status

    except Exception as error:

        return None, "", f"Erreur lors du chargement : {str(error)}"


# ==========================================
# 2. RÉSUMÉ AUTOMATIQUE
# ==========================================

def generate_summary(document_data):

    if not document_data:
        return "Veuillez d'abord importer un document."

    try:

        text = document_data["text"]

        summary = summarize_text(text)

        return summary

    except Exception as error:

        return f"Erreur lors du résumé : {str(error)}"


# ==========================================
# 3. QUESTIONS / RÉPONSES
# ==========================================

def ask_question(document_data, question):

    if not document_data:
        return "Veuillez d'abord importer un document."

    if not question or not question.strip():
        return "Veuillez saisir une question."

    try:

        text = document_data["text"]

        answer = answer_question(
            document_text=text,
            question=question
        )

        return answer

    except Exception as error:

        return f"Erreur lors de la réponse : {str(error)}"


# ==========================================
# 4. GÉNÉRATION DE QCM
# ==========================================

def create_quiz(document_data, number_of_questions):

    if not document_data:
        return {"Erreur": "Veuillez d'abord importer un document."}

    try:

        text = document_data["text"]

        quiz = generate_quiz(
            document_text=text,
            num_questions=int(number_of_questions)
        )

        return quiz

    except Exception as error:

        return {"Erreur": str(error)}


# ==========================================
# 5. INTERFACE GRADIO
# ==========================================

with gr.Blocks(
    title=PROJECT_NAME,
    theme=gr.themes.Soft()
) as app:

    document_state = gr.State(None)

    gr.Markdown(
        """
        # ToroHaySoratra-AI

        ### Assistant intelligent de traitement de documents multilingues

        Importez un document pour obtenir automatiquement son contenu,
        son résumé, des réponses à vos questions et des questionnaires.
        """
    )

    # --------------------------------------
    # IMPORTATION
    # --------------------------------------

    with gr.Tab("📄 Document"):

        file_input = gr.File(
            label="Importer un document",
            file_types=[".pdf", ".txt"],
            type="filepath"
        )

        language_input = gr.Dropdown(
            choices=list(LANGUAGES.keys()),
            value="Automatique",
            label="Langue du document"
        )

        load_button = gr.Button(
            "Charger le document",
            variant="primary"
        )

        document_status = gr.Markdown()

        document_preview = gr.Textbox(
            label="Contenu du document",
            lines=15,
            interactive=False
        )

        load_button.click(
            fn=process_document,
            inputs=[file_input, language_input],
            outputs=[
                document_state,
                document_preview,
                document_status
            ]
        )

    # --------------------------------------
    # RÉSUMÉ
    # --------------------------------------

    with gr.Tab("📝 Résumé"):

        gr.Markdown("## Résumé automatique du document")

        summary_button = gr.Button(
            "Générer le résumé",
            variant="primary"
        )

        summary_output = gr.Textbox(
            label="Résumé généré",
            lines=10
        )

        summary_button.click(
            fn=generate_summary,
            inputs=[document_state],
            outputs=[summary_output]
        )

    # --------------------------------------
    # QUESTIONS / RÉPONSES
    # --------------------------------------

    with gr.Tab("❓ Questions / Réponses"):

        gr.Markdown(
            """
            ## Posez une question sur votre document

            Le système recherche les informations pertinentes
            dans le document pour construire une réponse.
            """
        )

        question_input = gr.Textbox(
            label="Votre question",
            placeholder="Exemple : Qu'est-ce que l'informatique ?"
        )

        question_button = gr.Button(
            "Obtenir une réponse",
            variant="primary"
        )

        answer_output = gr.Textbox(
            label="Réponse",
            lines=5
        )

        question_button.click(
            fn=ask_question,
            inputs=[
                document_state,
                question_input
            ],
            outputs=[answer_output]
        )

    # --------------------------------------
    # GÉNÉRATION DE QCM
    # --------------------------------------

    with gr.Tab("📚 Génération de QCM"):

        gr.Markdown(
            """
            ## Générer un questionnaire

            Créez automatiquement des questions à partir
            des informations contenues dans votre document.
            """
        )

        number_questions = gr.Slider(
            minimum=1,
            maximum=10,
            value=5,
            step=1,
            label="Nombre de questions"
        )

        quiz_button = gr.Button(
            "Générer le QCM",
            variant="primary"
        )

        quiz_output = gr.JSON(
            label="Questionnaire généré"
        )

        quiz_button.click(
            fn=create_quiz,
            inputs=[
                document_state,
                number_questions
            ],
            outputs=[quiz_output]
        )

    # --------------------------------------
    # PIED DE PAGE
    # --------------------------------------

    gr.Markdown(
        """
        ---

        **ToroHaySoratra-AI**

        Projet d'intelligence artificielle multilingue.

        Langues ciblées : Français | English | Malagasy
        """
    )


# ==========================================
# 6. LANCEMENT
# ==========================================

if __name__ == "__main__":

    app.launch(
        server_name="127.0.0.1",
        server_port=7860,
        show_error=True
    )