import json
import os

PATH = "data/zenodo_14034510/"
FOLDERS = ["in-before", "out-before", "out-after", "baseline-before", "baseline-after"]

for folder in FOLDERS:
    folder_path = PATH + folder + "/"

    comments_count = 0
    total_toxicity = 0.0
    authors = set()

    for file_name in os.listdir(folder_path):
        if not file_name.startswith(folder):    # skips .DS_Store
            continue

        myfile = open(folder_path + file_name)
        for line in myfile:
            comment = json.loads(line)
            comments_count += 1
            authors.add(comment["author"])
            total_toxicity += comment["toxicity"]
        myfile.close()

    print(folder)
    print("  comments:", comments_count)
    print("  users:", len(authors))
    print("  average toxicity:", total_toxicity / comments_count)
