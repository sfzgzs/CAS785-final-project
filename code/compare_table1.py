
import csv

# Cima et al. (2025), Table 1. For each row:
# [core users, IN-BEFORE comments, OUT-BEFORE users, OUT-BEFORE comments, OUT-AFTER users, OUT-AFTER comments]
PAPER = {
    "chapotraphouse": [9295, 1368874, 9205, 3947894, 8319, 3157462],
    "the_donald": [4262, 619434, 4132, 2578026, 3145, 1434008],
    "darkhumorandmemes": [1632, 35561, 1617, 1246399, 1392, 689079],
    "consumeproduct": [1730, 60073, 1719, 1209933, 1275, 594349],
    "gendercritical": [1091, 94735, 1039, 511173, 706, 287877],
    "thenewright": [729, 5792, 726, 600057, 575, 308584],
    "soyboys": [596, 5102, 594, 454659, 432, 190570],
    "shitneoconssay": [559, 9178, 555, 338218, 384, 140619],
    "debatealtright": [488, 27814, 476, 274600, 328, 117281],
    "darkjokecentral": [316, 3214, 308, 307876, 270, 179067],
    "wojak": [244, 1666, 240, 210249, 170, 81142],
    "hatecrimehoaxes": [189, 775, 188, 185379, 143, 96457],
    "ccj2": [150, 9785, 145, 101165, 119, 63393],
    "imgoingtohellforthis2": [93, 376, 92, 74664, 72, 43018],
    "oandaexclusiveforum": [60, 1313, 59, 48774, 55, 35853],
    "banned total": [16828, 2243692, 16540, 8235086, 13963, 5592321],
    "askreddit": [15863, 3220750, 15850, 17014057, 15576, 12372977],
    "worldnews": [10051, 577777, 10050, 12728027, 9907, 9517097],
    "politics": [9002, 1862399, 8998, 11059478, 8862, 8328241],
    "baseline total": [16955, 5660926, 16937, 18480693, 16633, 13378316],
}

# read table 1: (group, user) -> comments before / after the ban
comments_before = {}
comments_after = {}
input_file = open("output/users.csv")
for row in csv.DictReader(input_file):
    author = (row["group"], row["user"])
    comments_before[author] = int(row["comments_count_before"])
    comments_after[author] = int(row["comments_count_after"])
input_file.close()

# read table 2: who belongs to each row of Table 1
members = {}            # row name -> set of authors
inside_comments = {}    # row name -> comments inside the subreddit(s)
input_file = open("output/subreddits.csv")
for row in csv.DictReader(input_file):
    author = (row["group"], row["user"])
    count = int(row["comments_count"])

    # each user counts for their subreddit's row AND their group's total row
    for name in [row["subreddit"], row["group"] + " total"]:
        if name not in members:
            members[name] = set()
            inside_comments[name] = 0
        members[name].add(author)
        inside_comments[name] += count
input_file.close()

# We reproduce the paper's toxicity results (Tables 3 and 4) and the banned rows of Table 1.
# The per-subreddit baseline rows of Table 1 cannot be rebuilt, because the released data
# does not include comments inside r/askreddit, r/worldnews and r/politics.
# So those rows are written as "-", and the baseline total is every baseline user.
members["baseline total"] = set()
for author in comments_before:
    if author[0] == "baseline":
        members["baseline total"].add(author)

# work out our numbers for every row and put them next to the paper's
# (each row is a list of 7 cells: the row name and 6 numbers)
rows = []
# the column titles are split over two header rows
rows.append(["", "IN-BEFORE", "IN-BEFORE", "OUT-BEFORE", "OUT-BEFORE", "OUT-AFTER", "OUT-AFTER"])
rows.append(["row", "core users", "comments", "users", "comments", "users", "comments"])
HEADER_ROWS = 2

for name in PAPER:
    # not in the released data (see the note above)
    if name in ["askreddit", "worldnews", "politics"]:
        rows.append([name, "-", "-", "-", "-", "-", "-"])
        continue

    authors = members.get(name, set())
    users_before = 0
    total_comments_before = 0
    users_after = 0
    total_comments_after = 0

    for author in authors:
        count_before = comments_before.get(author, 0)
        count_after = comments_after.get(author, 0)
        if count_before > 0:
            users_before += 1
            total_comments_before += count_before
        if count_after > 0:
            total_comments_after += count_after
        if count_before > 0 and count_after > 0:
            users_after += 1    # the paper counts only users who stayed (before and after)

    ours = [len(authors), inside_comments.get(name, 0), users_before,
            total_comments_before, users_after, total_comments_after]
    if name == "baseline total":
        ours[1] = "-"       # no comments inside the baseline subreddits in the dataset

    cells = []
    for i in range(6):
        if ours[i] == "-":
            cells.append("-")
        elif str(ours[i]) == str(PAPER[name][i]):
            cells.append(str(ours[i]))      # same as the paper: write it once
        # Our OUT comment counts are exactly one higher than the paper's in almost every
        # subreddit row. Recounting r/oandaexclusiveforum directly from the released files
        # gives our number (its intermediate files are not released).
        # It doesn't affect any toxicity result.
        elif ours[i] == PAPER[name][i] + 1:
            cells.append(str(PAPER[name][i]) + " (+1)")     # ours is one more than the paper
        else:
            cells.append(str(ours[i]) + " / " + str(PAPER[name][i]))

    rows.append([name] + cells)

# make every column as wide as its longest cell, filling the rest with spaces,
# so the columns line up when the table is read as plain text
widths = []
for column in range(7):
    longest = 0
    for row in rows:
        longest = max(longest, len(row[column]))
    widths.append(longest)

lines = []
for row in rows:
    padded = []
    for column in range(7):
        padded.append(row[column].ljust(widths[column]))    # ljust adds spaces on the right
    lines.append("| " + " | ".join(padded) + " |")
    if len(lines) == HEADER_ROWS:     # the line under the two header rows
        lines.append("|" + "|".join("-" * (width + 2) for width in widths) + "|")

output_file = open("output/table1_compare.md", "w")
output_file.write("Each cell: ours / paper; one number = same as the paper; \"n (+1)\" = paper n, ours n + 1; - = not in the released data\n\n" + "\n".join(lines) + "\n")
output_file.close()
print("\n".join(lines))
