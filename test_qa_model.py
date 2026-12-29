from transformers import pipeline

print("Chargement de QAmemBERT2...")

qa = pipeline(
    "question-answering",
    model="CATIE-AQ/QAmembert2",
    tokenizer="CATIE-AQ/QAmembert2"
)

context = (
    "Le français est une langue indo-européenne de la famille des langues "
    "romanes dont les locuteurs sont appelés francophones. Elle est parfois "
    "surnommée la langue de Molière. Le français est parlé, en 2023, sur tous "
    "les continents par environ 321 millions de personnes : 235 millions "
    "l'emploient quotidiennement et 90 millions en sont des locuteurs natifs. "
    "En 2018, 80 millions d'élèves et étudiants s'instruisent en français "
    "dans le monde. Selon l'Organisation internationale de la francophonie "
    "(OIF), il pourrait y avoir 700 millions de francophones sur Terre en 2050."
)

questions = [
    "Combien de personnes utilisent le français tous les jours ?",
    "Combien de personnes sont des locuteurs natifs ?",
    "Quelle est la capitale de Madagascar ?"
]

for question in questions:

    result = qa({
        "question": question,
        "context": context
    })

    print("\nQUESTION :", question)
    print("REPONSE :", result["answer"])
    print("SCORE :", result["score"])

    if result["score"] < 0.01:
        print("Information absente du document.")