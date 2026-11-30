import os

from transformers import AutoModelForSequenceClassification, AutoTokenizer

# downloads the two models and keeps a copy in data/models, so the scoring needs no internet
# (run from the top folder of the repo: python rescore/download_model.py)
# ``MODELS'' dictionary: short name -> name on Hugging Face
MODELS = {"offensive": "cardiffnlp/twitter-roberta-base-offensive",
          "toxicity": "s-nlp/roberta_toxicity_classifier"}

for name in MODELS:
    folder = "data/models/" + name
    if os.path.exists(folder + "/done"):
        print("already there:", name)
        continue
    tokenizer = AutoTokenizer.from_pretrained(MODELS[name])
    model = AutoModelForSequenceClassification.from_pretrained(MODELS[name])
    tokenizer.save_pretrained(folder)
    model.save_pretrained(folder)
    open(folder + "/done", "w").close()     # an empty file that says the model is complete
    print("model saved in", folder, "| labels:", model.config.id2label)
