import csv
import gzip
import json
import os
import sys
import time
import zipfile

import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

# scores every comment with one of two models: the probability (0-1) that the comment is offensive, or toxic
# writes one scores file per monthly data file, same order as the data: author,score
# (author, because only the baseline files have a comment id; with it we can check that the order matches)
# run from the top folder of the repo (needs a GPU, the data zips and data/models: see the README):
#   python rescore/score_comments.py toxicity test     only the first 20,000 comments, to measure the speed
#   python rescore/score_comments.py toxicity          every comment (skips the months that are already done)
#   (the same with "offensive" instead of "toxicity")

MODEL = sys.argv[1]
if MODEL not in ["offensive", "toxicity"]:
    sys.exit("the model must be offensive or toxicity")
TEST = len(sys.argv) > 2 and sys.argv[2] == "test"
TEST_COMMENTS = 20000
ALL_COMMENTS = 43368435     # comments in the four folders
BATCH_SIZE = 256            # how many comments the model scores at once
MAX_TOKENS = 128            # longer comments are cut to their first 128 tokens (word pieces)

FOLDERS = ["out-before", "out-after", "baseline-before", "baseline-after"]     # in-before is not needed
DATA_FOLDER = "data/zenodo_14034510/"      # the zip files, as downloaded by the Makefile
# each model has its own folder, and so does its test (so the full run never skips a test file)
SCORES_FOLDER = "data/scores_" + MODEL + "/"
if TEST:
    SCORES_FOLDER = "data/test_scores_" + MODEL + "/"
os.makedirs(SCORES_FOLDER, exist_ok=True)

tokenizer = AutoTokenizer.from_pretrained("data/models/" + MODEL)
model = AutoModelForSequenceClassification.from_pretrained("data/models/" + MODEL)
model = model.half().to("cuda")     # half: half precision, faster on a GPU
model.eval()
POSITIVE = 1        # the second output of both models is "offensive" / "toxic" (the quick check below shows it)


# the offensive model was trained on tweets with user names replaced by "@user" and links by "http"
def prepare(text):
    words = []
    for word in text.split():
        if word.startswith("@") and len(word) > 1:
            word = "@user"
        elif word.startswith("http"):
            word = "http"
        words.append(word)
    return " ".join(words)


# the probability that each comment of a list is offensive (or toxic)
def score(texts):
    prepared = []
    for text in texts:
        if MODEL == "offensive":
            text = prepare(text)
        prepared.append(text)
    inputs = tokenizer(prepared, truncation=True, max_length=MAX_TOKENS, padding=True, return_tensors="pt").to("cuda")
    with torch.no_grad():       # only scoring, no training
        probabilities = torch.softmax(model(**inputs).logits.float(), dim=1)
    return probabilities[:, POSITIVE].tolist()


# scores one batch and writes one line per comment
def score_and_write(authors, texts, writer):
    scores = score(texts)
    for i in range(len(scores)):
        writer.writerow([authors[i], round(scores[i], 6)])


# scores one monthly file inside a zip file, returns how many comments were scored
def score_file(zip_file, path_in_zip, scores_path):
    # ".part" until the file is complete: a stopped job never leaves a half file that looks done
    scores_file = gzip.open(scores_path + ".part", "wt", newline="")
    writer = csv.writer(scores_file)
    writer.writerow(["author", "score"])
    count = 0
    authors = []
    texts = []
    data_file = zip_file.open(path_in_zip)      # reads the file without unzipping it to disk
    for line in data_file:
        comment = json.loads(line)
        authors.append(comment["author"])
        texts.append(comment["text"] or "")
        count += 1
        if len(texts) == BATCH_SIZE:
            score_and_write(authors, texts, writer)
            authors = []
            texts = []
        if TEST and count == TEST_COMMENTS:
            break
    if len(texts) > 0:      # the last, smaller batch
        score_and_write(authors, texts, writer)
    data_file.close()
    scores_file.close()
    os.rename(scores_path + ".part", scores_path)
    return count


print("labels:", model.config.id2label)
print("quick check (the second should be much higher):", score(["have a nice day", "you are an idiot"]))

start = time.time()
scored = 0
for folder in FOLDERS:
    zip_file = zipfile.ZipFile(DATA_FOLDER + folder + ".zip")
    for path_in_zip in sorted(zip_file.namelist()):
        file_name = os.path.basename(path_in_zip)   # the name without the folder
        if not file_name.startswith(folder):        # skips .DS_Store, __MACOSX and the folder itself
            continue
        scores_path = SCORES_FOLDER + file_name + ".csv.gz"
        if os.path.exists(scores_path) and not TEST:
            print("already scored:", file_name)
            continue
        scored += score_file(zip_file, path_in_zip, scores_path)
        speed = scored / (time.time() - start)
        print(file_name, "| scored so far:", scored, "| per second:", round(speed), flush=True)
        if TEST:
            break
    if TEST:
        break

if TEST:
    print("all comments would take about", round(ALL_COMMENTS / speed / 3600, 1), "hours")
