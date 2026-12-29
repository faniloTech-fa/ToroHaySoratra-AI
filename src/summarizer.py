import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

MODEL_NAME = "plguillou/t5-base-fr-sum-cnndm"

tokenizer = None
model = None


def load_summarizer():
    """
    Télécharge et charge le modèle de résumé français.
    """

    global tokenizer, model

    if model is None:
        print("Chargement du modèle de résumé...")

        tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

        model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

        model.eval()

        print("Modèle chargé avec succès !")

    return tokenizer, model


def summarize_text(text, max_length=120):
    """
    Génère un résumé automatique en français.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Le texte ne doit pas être vide.")

    tokenizer, model = load_summarizer()

    inputs = tokenizer(
        "summarize: " + text,
        return_tensors="pt",
        max_length=512,
        truncation=True
    )

    with torch.inference_mode():
        summary_ids = model.generate(
    	inputs["input_ids"],
    	attention_mask=inputs["attention_mask"],
    	max_new_tokens=60,
    	num_beams=1,
    	do_sample=False
    )

    summary = tokenizer.decode(
        summary_ids[0],
        skip_special_tokens=True
    )

    return summary