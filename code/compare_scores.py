import csv
import random
import sys

from user import load_user_stats
from utils import format_table

# check: do our two extra scores tell the same story as the dataset's Detoxify toxicity?
# for each score and each matching method (M0, M1, M2, reuse):
#   - the banned users' and the controls' average score before and after the ban (every comment counts once)
#   - the effect of the ban (DiD), per comment and per user, with 95% ranges and the difference from M0,
#     worked out exactly like effects.py (same random seed, same order of random draws), so the Detoxify table
#     here must be the same as output/effects.md
# the three scores are on different scales, so we compare the direction of the effects and how the matching
# methods differ from each other, not the sizes of the numbers

RESAMPLES = 1000    # how many times we draw the users again

MATCHING_METHOD = ["M0", "M1", "M2", "reuse"]

# (the name in the User attributes, the title of its table)
# e.g. "new_toxicity" -> user.average_new_toxicity_before and user.average_new_toxicity_after
SCORES = [("toxicity", "Detoxify toxicity (the score in the dataset)"),
          ("new_toxicity", "new toxicity (s-nlp/roberta_toxicity_classifier)"),
          ("offensive", "offensiveness (cardiffnlp/twitter-roberta-base-offensive)")]


# a user's average <score> in a <period> ("before" or "after")
def user_average(user, score, period):
    return getattr(user, "average_" + score + "_" + period)     # e.g. user.average_offensive_before


# the average <score> of all the comments of a list of users in a <period> (every comment counts once)
# (a user's average times their number of comments = the total score of their comments)
def average_per_comment(users_list, score, period):
    total = 0.0
    count = 0
    for user in users_list:
        comments = getattr(user, "comments_count_" + period)
        total += user_average(user, score, period) * comments
        count += comments
    return total / count


# change in <score> (after - before) of a list of users, <averaging> is "per comment" or "per user"
def change(users_list, score, averaging):
    if averaging == "per user":
        total_change = 0.0
        for user in users_list:
            total_change += user_average(user, score, "after") - user_average(user, score, "before")
        return total_change / len(users_list)
    else:
        return average_per_comment(users_list, score, "after") - average_per_comment(users_list, score, "before")


# the controls of one matching method for a list of banned users
# M0: the M0 controls; M1, M2 and reuse: each banned user's own matched control (from ``matched'')
def get_controls(method, banned_list, m0_list, matched):
    if method == "M0":
        return m0_list
    controls = []
    for banned_user in banned_list:
        controls.append(matched[method][banned_user.name])
    return controls


# the effect of the ban on <score> with one matching method:
# banned users' change - their controls' change
def effect(method, banned_list, m0_list, matched, score, averaging):
    controls = get_controls(method, banned_list, m0_list, matched)
    return change(banned_list, score, averaging) - change(controls, score, averaging)


# resampling for one matching method: draws the users again at random RESAMPLES times,
# and each time works out the effect, and the effect minus the effect of M0
# returns two lists, with one number per resample: the effects and the differences from M0
def resample(method, banned_list, m0_list, matched, score, averaging):
    effects = []
    differences = []
    for i in range(RESAMPLES):
        # random.choices(a_list, k=n): picks n users of a_list at random, and the same user can be picked more than once
        banned_sample = random.choices(banned_list, k=len(banned_list))
        m0_sample = random.choices(m0_list, k=len(m0_list))

        method_effect = effect(method, banned_sample, m0_sample, matched, score, averaging)
        m0_effect = effect("M0", banned_sample, m0_sample, matched, score, averaging)
        effects.append(method_effect)
        differences.append(method_effect - m0_effect)
    return effects, differences     # returns both lists at once (used as: effects, differences = resample(...))


# the middle 95% of a list of numbers, written as "[low, high]"
# (with 1000 numbers sorted from smallest to largest: 25 numbers are below low, and 25 above high)
def range_95(values):
    values = sorted(values)
    low = values[int(0.025 * len(values))]          # with 1000 numbers: values[25], the 26th smallest
    high = values[int(0.975 * len(values)) - 1]     # with 1000 numbers: values[974], the 975th smallest
    return "[" + str(round(low, 4)) + ", " + str(round(high, 4)) + "]"


# a number rounded to 4 decimals, as text
def number_text(number):
    return str(round(number, 4))


users = load_user_stats()

# our two extra scores, from output/user_scores.csv (made by save_user_scores.py), added to each User
input_file = open("output/user_scores.csv")
for row in csv.DictReader(input_file):      # DictReader: each row is a dictionary, column title -> value
    user = users[(row["group"], row["user"])]
    # the extra scores come from the same comments, so the numbers of comments must be the same
    if int(row["comments_count_before"]) != user.comments_count_before or int(row["comments_count_after"]) != user.comments_count_after:
        sys.exit("different numbers of comments for user " + row["user"])
    if user.comments_count_before > 0:
        user.average_new_toxicity_before = float(row["average_new_toxicity_before"])
        user.average_offensive_before = float(row["average_offensive_before"])
    if user.comments_count_after > 0:
        user.average_new_toxicity_after = float(row["average_new_toxicity_after"])
        user.average_offensive_after = float(row["average_offensive_after"])
input_file.close()

# users who stayed (commented before and after the ban): the ones the effect compares
banned_users = []
m0_controls = []
for user in users.values():     # .values(): the User objects of the dictionary
    if user.comments_count_before > 0 and user.comments_count_after > 0:
        if user.group == "banned":
            banned_users.append(user)
        else:
            m0_controls.append(user)

# ``matched'' dictionary of dictionaries: matching method -> {<banned user id>: their control (User)}
# e.g. matched["M1"]["t2_abc"] is the control that M1 picked for the banned user t2_abc
matched = {"M1": {}, "M2": {}, "reuse": {}}
input_file = open("output/matches.csv")
for row in csv.DictReader(input_file):
    control = users[("baseline", row["control_user"])]
    matched[row["matching_method"]][row["banned_user"]] = control
input_file.close()

# one table per score, one row per matching method
tables = []
for score, title in SCORES:
    random.seed(0)      # the same random draws for every score, as in effects.py (so the Detoxify table matches it)

    # column titles split over 2 header rows
    rows = []
    rows.append(["", "banned users", "controls", "effect per comment", "per comment: difference",
                 "effect per user", "per user: difference"])
    rows.append(["matching method", "before -> after", "before -> after", "[95% range]", "from M0 [95% range]",
                 "[95% range]", "from M0 [95% range]"])
    HEADER_ROWS = 2

    for method in MATCHING_METHOD:
        controls = get_controls(method, banned_users, m0_controls, matched)
        banned_cell = (number_text(average_per_comment(banned_users, score, "before")) + " -> "
                       + number_text(average_per_comment(banned_users, score, "after")))
        controls_cell = (number_text(average_per_comment(controls, score, "before")) + " -> "
                         + number_text(average_per_comment(controls, score, "after")))
        row = [method, banned_cell, controls_cell]

        for averaging in ["per comment", "per user"]:
            method_effect = effect(method, banned_users, m0_controls, matched, score, averaging)
            m0_effect = effect("M0", banned_users, m0_controls, matched, score, averaging)
            effects, differences = resample(method, banned_users, m0_controls, matched, score, averaging)

            # first cell: the effect and its 95% range
            row.append(number_text(method_effect) + " " + range_95(effects))

            # second cell: the difference from M0 and its 95% range (M0 minus itself is always 0, so we write "-")
            if method == "M0":
                row.append("-")
            else:
                row.append(number_text(method_effect - m0_effect) + " " + range_95(differences))
        rows.append(row)
        print("done:", score, method)       # the resampling takes a while, so we show how far it is

    tables.append(title + "\n\n" + format_table(rows, HEADER_ROWS))

note = ("before -> after: average score of all comments (every comment counts once)\n"
        + "effect: banned users' change minus the controls' change (negative = the score dropped after the ban); "
        + str(RESAMPLES) + " resamples\n"
        + str(len(banned_users)) + " banned users; " + str(len(m0_controls)) + " controls in M0")

output_file = open("output/scores.md", "w")
output_file.write("\n\n".join(tables) + "\n\n" + note + "\n")
output_file.close()
print("\n\n".join(tables))
print(note)
