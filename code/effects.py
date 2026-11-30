import csv
import random

from user import load_user_stats
from utils import format_table

# RQ2: does the estimated effect of the ban depend on the matching method?
# effect = banned users' change in toxicity (after - before) - controls' change in toxicity (after - before)
# (the difference in differences, DiD; negative = the banned users became less toxic than the controls)
# two ways of averaging the change:
#   per comment  every comment counts once: the paper's way (Table 4)
#   per user     every user counts once
# 95% range: draw the users again at random (with repeats) 1000 times, work out the effect each time,
# and keep the middle 95%; a method differs from M0 if the range of its difference from M0 does not include 0

random.seed(0)      # fixes the random draws, so every run gives the same ranges (for reproducibility)
RESAMPLES = 1000    # how many times we draw the users again

MATCHING_METHOD = ["M0", "M1", "M2", "reuse"]


# change in toxicity of a list of users, every user counts once:
# the average, over the users, of (their average toxicity after - their average toxicity before)
def change_per_user(users_list):
    total_change = 0.0
    for user in users_list:
        total_change += user.average_toxicity_after - user.average_toxicity_before
    return total_change / len(users_list)


# change in toxicity of a list of users, every comment counts once:
# (average toxicity of all their comments after) - (average toxicity of all their comments before)
def change_per_comment(users_list):
    total_before = 0.0      # total toxicity of all comments before the ban
    count_before = 0        # number of comments before the ban
    total_after = 0.0       # total toxicity of all comments after the ban
    count_after = 0         # number of comments after the ban
    for user in users_list:
        # a user's average toxicity times their number of comments = the total toxicity of their comments
        total_before += user.average_toxicity_before * user.comments_count_before
        count_before += user.comments_count_before
        total_after += user.average_toxicity_after * user.comments_count_after
        count_after += user.comments_count_after
    average_before = total_before / count_before
    average_after = total_after / count_after
    return average_after - average_before


# change in toxicity of a list of users, <averaging> is "per comment" or "per user"
def change(users_list, averaging):
    if averaging == "per user":
        return change_per_user(users_list)
    else:
        return change_per_comment(users_list)


# the controls of one matching method for a list of banned users
# M0: the M0 controls; M1, M2 and reuse: each banned user's own matched control (from ``matched'')
def get_controls(method, banned_list, m0_list, matched):
    if method == "M0":
        return m0_list
    controls = []
    for banned_user in banned_list:
        controls.append(matched[method][banned_user.name])
    return controls


# the effect of the ban with one matching method:
# banned users' change in toxicity - their controls' change in toxicity
def effect(method, banned_list, m0_list, matched, averaging):
    controls = get_controls(method, banned_list, m0_list, matched)
    return change(banned_list, averaging) - change(controls, averaging)


# resampling for one matching method: draws the users again at random RESAMPLES times,
# and each time works out the effect, and the effect minus the effect of M0
# returns two lists, with one number per resample: the effects and the differences from M0
def resample(method, banned_list, m0_list, matched, averaging):
    effects = []
    differences = []
    for i in range(RESAMPLES):
        # random.choices(a_list, k=n): picks n users of a_list at random, and the same user can be picked more than once
        # (so each sample has as many users as the original list, but some appear twice and some not at all)
        banned_sample = random.choices(banned_list, k=len(banned_list))
        m0_sample = random.choices(m0_list, k=len(m0_list))

        method_effect = effect(method, banned_sample, m0_sample, matched, averaging)
        m0_effect = effect("M0", banned_sample, m0_sample, matched, averaging)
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


# users who stayed (commented before and after the ban): the ones the effect compares
users = load_user_stats()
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
for row in csv.DictReader(input_file):      # DictReader: each row is a dictionary, column title -> value
    control = users[("baseline", row["control_user"])]
    matched[row["matching_method"]][row["banned_user"]] = control
input_file.close()

# one row per matching method: effect and difference from M0, per comment and per user
# column titles split over 2 header rows
rows = []
rows.append(["", "effect per comment", "per comment: difference", "effect per user", "per user: difference"])
rows.append(["matching method", "[95% range]", "from M0 [95% range]", "[95% range]", "from M0 [95% range]"])
HEADER_ROWS = 2

for method in MATCHING_METHOD:
    row = [method]
    for averaging in ["per comment", "per user"]:
        method_effect = effect(method, banned_users, m0_controls, matched, averaging)
        m0_effect = effect("M0", banned_users, m0_controls, matched, averaging)
        effects, differences = resample(method, banned_users, m0_controls, matched, averaging)

        # first cell: the effect and its 95% range
        row.append(str(round(method_effect, 4)) + " " + range_95(effects))

        # second cell: the difference from M0 and its 95% range (M0 minus itself is always 0, so we write "-")
        if method == "M0":
            row.append("-")
        else:
            row.append(str(round(method_effect - m0_effect, 4)) + " " + range_95(differences))
    rows.append(row)
    print("done:", method)      # the resampling takes a while, so we show how far it is

table = format_table(rows, HEADER_ROWS)
note = ("effect: banned users' change in toxicity minus the controls' change (negative = the ban lowered toxicity)\n"
        + "the paper's effect (Table 4, per comment) is -0.006; " + str(RESAMPLES) + " resamples\n"
        + str(len(banned_users)) + " banned users; " + str(len(m0_controls)) + " controls in M0")

output_file = open("output/effects.md", "w")
output_file.write(table + "\n\n" + note + "\n")
output_file.close()
print(table)
print(note)
