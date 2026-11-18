import csv
import json
import os

PATH = "data/zenodo_14034510/"
FOLDERS = ["out-before", "out-after", "baseline-before", "baseline-after"]

# each dictionary: (group, author) -> one number
comments_count_before = {}
total_toxicity_before = {}
comments_count_after = {}
total_toxicity_after = {}

for folder in FOLDERS:
    if folder.startswith("out"):
        group = "banned"
    else:
        group = "baseline"

    if folder.endswith("before"):
        period = "before"
    else:
        period = "after"

    folder_path = PATH + folder + "/"

    for file_name in os.listdir(folder_path):
        if not file_name.startswith(folder):    # skips .DS_Store
            continue

        myfile = open(folder_path + file_name)
        for line in myfile:
            comment = json.loads(line)
            author = (group, comment["author"])

            if period == "before":
                comments_count_before[author] = comments_count_before.get(author, 0) + 1
                total_toxicity_before[author] = total_toxicity_before.get(author, 0.0) + comment["toxicity"]
            else:
                comments_count_after[author] = comments_count_after.get(author, 0) + 1
                total_toxicity_after[author] = total_toxicity_after.get(author, 0.0) + comment["toxicity"]
        myfile.close()

    print("done:", folder)

# every author who appears before, after, or both
authors = set(comments_count_before)
authors.update(comments_count_after)

# write one row per author
os.makedirs("output", exist_ok=True)
output_file = open("output/users.csv", "w", newline="")
writer = csv.writer(output_file)
writer.writerow(["group", "user", "comments_count_before", "average_toxicity_before",
                 "comments_count_after", "average_toxicity_after"])

for author in authors:
    group, user = author
    count_before = comments_count_before.get(author, 0)
    count_after = comments_count_after.get(author, 0)

    if count_before > 0:
        average_toxicity_before = total_toxicity_before[author] / count_before
    else:
        average_toxicity_before = ""    # no comments before

    if count_after > 0:
        average_toxicity_after = total_toxicity_after[author] / count_after
    else:
        average_toxicity_after = ""     # no comments after: this user left

    writer.writerow([group, user, count_before, average_toxicity_before,
                     count_after, average_toxicity_after])

output_file.close()
print("users:", len(authors))
