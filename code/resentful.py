import csv
import math

from user import load_user_stats
from utils import format_table

# RQ3: are resentful users as common among matched controls as among banned users?
# resentful (Cima et al. 2025): a user whose average toxicity rose by more than 0.1 after the ban
# two-proportion test: is the share of resentful users really different between banned users and controls?
# (p-value below 0.05: the shares differ; with reuse, controls can count more than once, so it's only a rough guide)

MATCHING_METHOD = ["M0", "M1", "M2", "reuse"]


# how many users of a list are resentful (their average toxicity rose by more than 0.1)
def resentful_count(users_list):
    count = 0
    for user in users_list:
        rise = user.average_toxicity_after - user.average_toxicity_before
        if rise > 0.1:
            count += 1
    return count


# p-value of the two-proportion test: <count_1> resentful users out of <n_1>, against <count_2> out of <n_2>
def two_proportion_p_value(count_1, n_1, count_2, n_2):
    share_1 = count_1 / n_1                             # share of resentful users in the first group
    share_2 = count_2 / n_2                             # share of resentful users in the second group
    share_both = (count_1 + count_2) / (n_1 + n_2)      # share when the two groups are put together

    # z: how far apart the two shares are, compared with how far apart they could be by chance
    standard_error = math.sqrt(share_both * (1 - share_both) * (1 / n_1 + 1 / n_2))
    z = (share_1 - share_2) / standard_error

    # the p-value: the chance of a z at least this far from 0 (on either side) if the two shares were really equal
    # (math.erfc gives this chance from the normal distribution)
    return math.erfc(abs(z) / math.sqrt(2))


# a count and its share, e.g. "763 (5.5%)"
def count_and_percent(count, n):
    percent = round(100 * count / n, 1)
    return str(count) + " (" + str(percent) + "%)"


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

# ``controls_by_method'' dictionary: matching method -> list of its control users
# (with reuse, a control used for several banned users is in the list several times)
controls_by_method = {"M0": m0_controls, "M1": [], "M2": [], "reuse": []}
input_file = open("output/matches.csv")
for row in csv.DictReader(input_file):      # DictReader: each row is a dictionary, column title -> value
    control = users[("baseline", row["control_user"])]
    controls_by_method[row["matching_method"]].append(control)
input_file.close()

banned_resentful = resentful_count(banned_users)

# one row per matching method: resentful banned users, resentful controls, and the p-value
rows = []
rows.append(["matching method", "resentful banned users", "resentful controls", "p-value"])
for method in MATCHING_METHOD:
    controls = controls_by_method[method]
    controls_resentful = resentful_count(controls)
    p_value = two_proportion_p_value(banned_resentful, len(banned_users), controls_resentful, len(controls))

    banned_cell = count_and_percent(banned_resentful, len(banned_users))
    controls_cell = count_and_percent(controls_resentful, len(controls))
    rows.append([method, banned_cell, controls_cell, str(round(p_value, 4))])

table = format_table(rows)
note = ("resentful: average toxicity rose by more than 0.1 after the ban (the paper reports about 5% of banned users)\n"
        + str(len(banned_users)) + " banned users; " + str(len(m0_controls)) + " controls in M0")

output_file = open("output/resentful.md", "w")
output_file.write(table + "\n\n" + note + "\n")
output_file.close()
print(table)
print(note)
