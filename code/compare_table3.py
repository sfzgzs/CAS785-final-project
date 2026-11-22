import csv
import statistics

# Cima et al. (2025), Table 3. For each row:
# [left: users, mean, stdev,  stayed: users, mean before, stdev before, mean after, stdev after]
# "left" = commented before the ban but not after; "stayed" = commented before and after.
# Mean and stdev are taken over users (each user's average toxicity counts once).
PAPER = {
    "chapotraphouse": [886, 0.163, 0.123, 8319, 0.145, 0.084, 0.138, 0.094],
    "the_donald": [987, 0.163, 0.122, 3145, 0.145, 0.081, 0.145, 0.113],
    "darkhumorandmemes": [225, 0.183, 0.108, 1392, 0.161, 0.073, 0.154, 0.098],
    "consumeproduct": [444, 0.190, 0.090, 1275, 0.158, 0.045, 0.160, 0.099],
    "gendercritical": [333, 0.184, 0.119, 706, 0.167, 0.071, 0.141, 0.116],
    "thenewright": [151, 0.177, 0.092, 575, 0.153, 0.076, 0.145, 0.098],
    "soyboys": [162, 0.200, 0.074, 432, 0.177, 0.072, 0.163, 0.087],
    "shitneoconssay": [171, 0.190, 0.084, 384, 0.165, 0.071, 0.160, 0.098],
    "debatealtright": [148, 0.171, 0.084, 328, 0.153, 0.070, 0.155, 0.115],
    "darkjokecentral": [38, 0.221, 0.154, 270, 0.155, 0.070, 0.144, 0.092],
    "wojak": [70, 0.192, 0.068, 170, 0.160, 0.065, 0.143, 0.044],
    "hatecrimehoaxes": [45, 0.175, 0.073, 143, 0.166, 0.074, 0.158, 0.111],
    "ccj2": [26, 0.188, 0.093, 119, 0.133, 0.076, 0.125, 0.106],
    "imgoingtohellforthis2": [20, 0.202, 0.144, 72, 0.169, 0.077, 0.187, 0.141],
    "oandaexclusiveforum": [4, 0.129, 0.107, 55, 0.188, 0.086, 0.182, 0.092],
    "banned total": [2577, 0.167, 0.120, 13963, 0.147, 0.083, 0.141, 0.101],
    "askreddit": [274, 0.146, 0.093, 15576, 0.121, 0.066, 0.120, 0.072],
    "worldnews": [143, 0.146, 0.083, 9907, 0.125, 0.067, 0.124, 0.072],
    "politics": [136, 0.146, 0.079, 8862, 0.125, 0.068, 0.124, 0.072],
    "baseline total": [304, 0.145, 0.096, 16633, 0.120, 0.067, 0.119, 0.073],
}

# read table 1: (group, user) -> comments and average toxicity before / after the ban
comments_before = {}
comments_after = {}
toxicity_before = {}
toxicity_after = {}
input_file = open("output/users.csv")
for row in csv.DictReader(input_file):
    author = (row["group"], row["user"])
    comments_before[author] = int(row["comments_count_before"])
    comments_after[author] = int(row["comments_count_after"])
    if comments_before[author] > 0:
        toxicity_before[author] = float(row["average_toxicity_before"])
    if comments_after[author] > 0:
        toxicity_after[author] = float(row["average_toxicity_after"])
input_file.close()

# read table 2: who belongs to each row
members = {}    # row name -> set of authors
input_file = open("output/subreddits.csv")
for row in csv.DictReader(input_file):
    author = (row["group"], row["user"])
    # each user counts for their subreddit's row AND their group's total row
    for name in [row["subreddit"], row["group"] + " total"]:
        if name not in members:
            members[name] = set()
        members[name].add(author)
input_file.close()

# The dataset has no comments inside r/askreddit, r/worldnews or r/politics,
# so the baseline subreddit rows stay empty and the baseline total is every baseline user.
members["baseline total"] = set()
for author in comments_before:
    if author[0] == "baseline":
        members["baseline total"].add(author)


def stdev(values):
    """Sample standard deviation; empty if there are fewer than 2 values."""
    if len(values) < 2:
        return ""
    return statistics.stdev(values)


def cell(value):
    """Round decimals to 3 places so they look like the paper's."""
    if isinstance(value, float):
        return str(round(value, 3))
    return str(value)


def compare(ours, paper):
    """One cell: the number once if it's the same as the paper's, otherwise "ours / paper"."""
    if cell(ours) == cell(paper):
        return cell(ours)
    return cell(ours) + " / " + cell(paper)


# each row is a list of cells: the row name and 8 numbers
rows = []
# the column titles are split over two header rows
rows.append(["", "left:", "left:", "left:", "stayed:", "stayed:", "stayed:", "stayed:", "stayed:"])
rows.append(["row", "users", "mean", "stdev", "users", "mean before", "stdev before", "mean after", "stdev after"])
HEADER_ROWS = 2

for name in PAPER:
    if name not in members:     # a row we cannot rebuild from the dataset
        rows.append([name] + ["-"] * 8)
        continue

    left = []               # average toxicity before, of users who left
    stayed_before = []      # average toxicity before, of users who stayed
    stayed_after = []       # average toxicity after, of the same users

    for author in members.get(name, set()):
        if comments_before.get(author, 0) == 0:
            continue        # only users who commented before the ban
        if comments_after.get(author, 0) == 0:
            left.append(toxicity_before[author])
        else:
            stayed_before.append(toxicity_before[author])
            stayed_after.append(toxicity_after[author])

    ours = [len(left), statistics.mean(left), stdev(left),
            len(stayed_before), statistics.mean(stayed_before), stdev(stayed_before),
            statistics.mean(stayed_after), stdev(stayed_after)]

    cells = []
    for i in range(8):
        cells.append(compare(ours[i], PAPER[name][i]))
    rows.append([name] + cells)

# make every column as wide as its longest cell, filling the rest with spaces,
# so the columns line up when the table is read as plain text
widths = []
for column in range(len(rows[0])):
    longest = 0
    for row in rows:
        longest = max(longest, len(row[column]))
    widths.append(longest)

lines = []
for row in rows:
    padded = []
    for column in range(len(row)):
        padded.append(row[column].ljust(widths[column]))    # ljust adds spaces on the right
    lines.append("| " + " | ".join(padded) + " |")
    if len(lines) == HEADER_ROWS:     # the line under the two header rows
        lines.append("|" + "|".join("-" * (width + 2) for width in widths) + "|")

output_file = open("output/table3.md", "w")
output_file.write("Each cell: ours / paper; one number = same as the paper; - = not in the released data\n\n" + "\n".join(lines) + "\n")
output_file.close()
print("\n".join(lines))
