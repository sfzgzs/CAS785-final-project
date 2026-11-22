import csv
import statistics

# Cima et al. (2025), Table 4. For each row:
# [mean: ABA vs. BEF, mean: BEF vs. AFT (DiD), stdev: ABA vs. BEF, stdev: BEF vs. AFT]
# ABA = users who left (before the ban), BEF / AFT = users who stayed, before / after the ban.
# Every column is a simple subtraction (stayed minus left, after minus before), except
# "mean: BEF vs. AFT", which is the Difference-in-Differences:
#   (change of this row's users) minus (change of the whole baseline group).
# The paper has no DiD for the baseline rows (None).
# We leave out the significance stars (t-tests and F-tests) for now.
PAPER = {
    "chapotraphouse": [-0.018, -0.005, -0.047, 0.012],
    "the_donald": [-0.018, -0.005, -0.046, 0.040],
    "darkhumorandmemes": [-0.022, -0.009, -0.047, 0.030],
    "consumeproduct": [-0.032, -0.009, -0.024, 0.029],
    "gendercritical": [-0.017, -0.019, -0.029, 0.023],
    "thenewright": [-0.024, -0.009, -0.018, 0.026],
    "soyboys": [-0.023, -0.011, -0.020, 0.012],
    "shitneoconssay": [-0.025, -0.007, -0.010, 0.031],
    "debatealtright": [-0.018, -0.002, -0.017, 0.052],
    "darkjokecentral": [-0.066, -0.005, -0.103, 0.024],
    "wojak": [-0.032, -0.011, -0.005, 0.044],
    "hatecrimehoaxes": [-0.009, -0.004, 0.020, 0.015],
    "ccj2": [-0.055, -0.008, -0.018, 0.033],
    "imgoingtohellforthis2": [-0.033, -0.004, -0.017, 0.065],
    "oandaexclusiveforum": [0.059, -0.010, -0.024, 0.009],
    "banned total": [-0.020, -0.006, -0.044, -0.077],
    "askreddit": [-0.025, None, 0.033, 0.007],
    "worldnews": [-0.021, None, 0.020, 0.006],
    "politics": [-0.021, None, 0.016, 0.006],
    "baseline total": [-0.025, None, 0.037, 0.007],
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


def split_users(name):
    """Users of one row who commented before the ban: those who left, and those who stayed."""
    left = []
    stayed = []
    for author in members.get(name, set()):
        if comments_before.get(author, 0) == 0:
            continue
        if comments_after.get(author, 0) == 0:
            left.append(author)
        else:
            stayed.append(author)
    return left, stayed


def change_per_user(stayed):
    """Mean toxicity after minus before; every user counts once."""
    before = statistics.mean([toxicity_before[a] for a in stayed])
    after = statistics.mean([toxicity_after[a] for a in stayed])
    return after - before


def change_per_comment(stayed):
    """Mean toxicity after minus before; every comment counts once (active users count more)."""
    total_before = 0.0
    count_before = 0
    total_after = 0.0
    count_after = 0
    for a in stayed:
        total_before += toxicity_before[a] * comments_before[a]
        count_before += comments_before[a]
        total_after += toxicity_after[a] * comments_after[a]
        count_after += comments_after[a]
    return total_after / count_after - total_before / count_before


def cell(value):
    if value is None:
        return "-"
    return str(round(value, 3))


def compare(ours, paper):
    """One cell: the number once if it's the same as the paper's, otherwise "ours / paper"."""
    if cell(ours) == cell(paper):
        return cell(ours)
    return cell(ours) + " / " + cell(paper)


baseline_left, baseline_stayed = split_users("baseline total")
baseline_change_per_user = change_per_user(baseline_stayed)
baseline_change_per_comment = change_per_comment(baseline_stayed)

# each row is a list of cells: the row name and 6 numbers
# the column titles are long, so they are split over three header rows
rows = []
# (in the paper, ABA = users who left, BEF / AFT = users who stayed, before / after the ban)
rows.append(["", "mean toxicity", "effect of the", "effect of the", "effect of the", "toxicity stdev", "toxicity stdev"])
rows.append(["", "before ban:", "ban (DiD): ours,", "ban (DiD): ours,", "ban (DiD):", "before ban:", "of stayed:"])
rows.append(["row", "diff: stayed - left", "every user once", "every comment once", "paper", "diff: stayed - left", "diff: after - before"])
HEADER_ROWS = 3

for name in PAPER:
    if name not in members:     # a row we cannot rebuild from the dataset
        rows.append([name] + ["-"] * 6)
        continue

    left, stayed = split_users(name)
    left_before = [toxicity_before[a] for a in left]
    stayed_before = [toxicity_before[a] for a in stayed]
    stayed_after = [toxicity_after[a] for a in stayed]
    paper = PAPER[name]

    mean_aba_vs_bef = statistics.mean(stayed_before) - statistics.mean(left_before)
    stdev_aba_vs_bef = statistics.stdev(stayed_before) - statistics.stdev(left_before)
    stdev_bef_vs_aft = statistics.stdev(stayed_after) - statistics.stdev(stayed_before)

    if name.startswith("baseline") or name in ["askreddit", "worldnews", "politics"]:
        did_per_user = None
        did_per_comment = None
    else:
        did_per_user = change_per_user(stayed) - baseline_change_per_user
        did_per_comment = change_per_comment(stayed) - baseline_change_per_comment

    rows.append([name,
                 compare(mean_aba_vs_bef, paper[0]),
                 cell(did_per_user),
                 cell(did_per_comment),
                 cell(paper[1]),
                 compare(stdev_aba_vs_bef, paper[2]),
                 compare(stdev_bef_vs_aft, paper[3])])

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
    if len(lines) == HEADER_ROWS:     # the line under the header rows
        lines.append("|" + "|".join("-" * (width + 2) for width in widths) + "|")

output_file = open("output/table4.md", "w")
output_file.write("Each cell: ours / paper; one number = same as the paper (the DiD columns are shown separately); - = not in the released data\n\n" + "\n".join(lines) + "\n")
output_file.close()
print("\n".join(lines))
