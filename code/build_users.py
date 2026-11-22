
import csv
import json
import os

PATH = "data/zenodo_14034510/"
FOLDERS = ["in-before", "out-before", "out-after", "baseline-before", "baseline-after"]
BASELINE_SUBREDDITS = ["askreddit", "worldnews", "politics"]

# ``comments_count_before'' dictionary: (<group>, <author>) -> the number of comments of <author> before the ban
# <group> is  either the string "baseline" or "banned" (based on the folder the data comes from)
# <author>  author's id from the field "author" in the data record
comments_count_before = {}

# ``total_toxicity_before'' dictionary: (<group>, <author>) -> the avergae toxicity of comments of <author> before the ban
# <group> is  either the string "baseline" or "banned" (based on the folder the data comes from)
# <author>  author's id from the field "author" in the data record
total_toxicity_before = {}

# ``comments_count_after'' dictionary: (<group>, <author>) -> the number of comments of <author> before the ban
# <group> is  either the string "baseline" or "banned" (based on the folder the data comes from)
# <author>  author's id from the field "author" in the data record

comments_count_after = {}

# ``total_toxicity_after'' dictionary: (<group>, <author>) -> the avergae toxicity of comments of <author> after the ban
# <group> is  either the string "baseline" or "banned" (based on the folder the data comes from)
# <author>  author's id from the field "author" in the data record
total_toxicity_after = {}

# (<group>, <author>, <subreddit>) -> comments count inside that subreddit before the ban
# <group> is  either the string "baseline" or "banned" (based on the folder the data comes from)
# <author>  author's id from the field "author" in the data record
# <subreddit>  subreddit's name from the field "subreddit" in the data record
subreddit_comments_count = {}

for folder in FOLDERS:
    if folder.startswith("baseline"):
        group = "baseline"
    else:
        group = "banned"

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
            subreddit = comment["subreddit"].lower()

            if folder == "in-before" or (folder == "baseline-before" and subreddit in BASELINE_SUBREDDITS):
                key = (group, comment["author"], subreddit)
                subreddit_comments_count[key] = subreddit_comments_count.get(key, 0) + 1

            if folder == "in-before":
                continue

            author = (group, comment["author"])
            if period == "before":
                comments_count_before[author] = comments_count_before.get(author, 0) + 1
                total_toxicity_before[author] = total_toxicity_before.get(author, 0.0) + comment["toxicity"]
            else:
                comments_count_after[author] = comments_count_after.get(author, 0) + 1
                total_toxicity_after[author] = total_toxicity_after.get(author, 0.0) + comment["toxicity"]
        myfile.close()

    print("done:", folder)

# ``authors'' is the set of all authors who appear before or after the ban
authors = set(comments_count_before)
authors.update(comments_count_after)


os.makedirs("output", exist_ok=True)

# aggregate results per author saved in  (output/users.csv)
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
print("number of users:", len(authors))

# helper table 2 (output/subreddits.csv): one row per (author, subreddit they belong to)
output_file = open("output/subreddits.csv", "w", newline="")
writer = csv.writer(output_file)
writer.writerow(["group", "user", "subreddit", "comments_count"])

for key in subreddit_comments_count:
    group, user, subreddit = key
    writer.writerow([group, user, subreddit, subreddit_comments_count[key]])

output_file.close()
print("user-subreddit pairs:", len(subreddit_comments_count))
