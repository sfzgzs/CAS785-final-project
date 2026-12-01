import csv
import gzip
import json
import os
import sys

from user import PATH

# reads our two extra scores per comment (computed with rescore/, downloaded with ``make getscores'')
# and writes output/user_scores.csv: for every user, their average new toxicity and average offensiveness,
# before and after the ban (slow: one pass over all comments, like save_user_stats.py)
#   new toxicity  s-nlp/roberta_toxicity_classifier: probability that the comment is toxic
#   offensive     cardiffnlp/twitter-roberta-base-offensive: probability that the comment is offensive
# each scores file has one line per comment (author,score), in the same order as its data file,
# so we read the two side by side; the author must be the same on both lines (this checks that they line up)

SCORE_FOLDERS = ["out-before", "out-after", "baseline-before", "baseline-after"]    # in-before is not needed

COLUMNS = ["group", "user", "comments_count_before", "average_new_toxicity_before", "average_offensive_before",
           "comments_count_after", "average_new_toxicity_after", "average_offensive_after"]


# an empty set of running totals for one user
def new_totals():
    return {"count_before": 0, "new_toxicity_before": 0.0, "offensive_before": 0.0,
            "count_after": 0, "new_toxicity_after": 0.0, "offensive_after": 0.0}


# average = total / count (None if there are no comments in that period)
def average_or_none(total, count):
    if count == 0:
        return None
    return total / count


# ``totals'' dictionary: (<group>, <author>) -> their running totals (see new_totals)
totals = {}

for folder in SCORE_FOLDERS:
    if folder.startswith("baseline"):
        group = "baseline"
    else:
        group = "banned"

    if folder.endswith("before"):
        period = "before"
    else:
        period = "after"

    for file_name in sorted(os.listdir(PATH + folder)):
        if not file_name.startswith(folder):    # skips .DS_Store
            continue

        data_file = open(PATH + folder + "/" + file_name)
        # gzip.open(..., "rt"): opens a compressed file and reads it as text
        toxicity_file = gzip.open("data/scores_toxicity/" + file_name + ".csv.gz", "rt")
        offensive_file = gzip.open("data/scores_offensive/" + file_name + ".csv.gz", "rt")
        toxicity_reader = csv.reader(toxicity_file)
        offensive_reader = csv.reader(offensive_file)
        next(toxicity_reader)       # next(...): reads one row, here the header row (author,score), which we skip
        next(offensive_reader)

        for line in data_file:
            comment = json.loads(line)
            toxicity_row = next(toxicity_reader)        # the matching line of each scores file: [author, score]
            offensive_row = next(offensive_reader)
            if toxicity_row[0] != comment["author"] or offensive_row[0] != comment["author"]:
                sys.exit("the scores do not line up with the data in " + file_name)

            author = (group, comment["author"])
            if author not in totals:
                totals[author] = new_totals()
            user_totals = totals[author]
            user_totals["count_" + period] += 1
            user_totals["new_toxicity_" + period] += float(toxicity_row[1])
            user_totals["offensive_" + period] += float(offensive_row[1])

        # a scores file must not have more lines than its data file (next(..., None) gives None at the end)
        if next(toxicity_reader, None) is not None or next(offensive_reader, None) is not None:
            sys.exit("a scores file has more lines than the data in " + file_name)

        data_file.close()
        toxicity_file.close()
        offensive_file.close()
    print("done:", folder)

os.makedirs("output", exist_ok=True)       # makes the output folder if it's not there yet
output_file = open("output/user_scores.csv", "w", newline="")
writer = csv.writer(output_file)
writer.writerow(COLUMNS)
for author in totals:
    group, name = author
    user_totals = totals[author]
    writer.writerow([group, name,
                     user_totals["count_before"],
                     average_or_none(user_totals["new_toxicity_before"], user_totals["count_before"]),
                     average_or_none(user_totals["offensive_before"], user_totals["count_before"]),
                     user_totals["count_after"],
                     average_or_none(user_totals["new_toxicity_after"], user_totals["count_after"]),
                     average_or_none(user_totals["offensive_after"], user_totals["count_after"])])
output_file.close()
print("number of users:", len(totals))
