import csv
import math
import statistics

from user import CHARACTERISTICS, get_characteristic_values, load_user_stats
from utils import format_table

# RQ1: before the ban, how similar are the controls of each matching method to the banned users?
#   M0     Cima et al.'s controls (all controls who stayed)
#   M1     greedy matching, M2 optimal matching, reuse: closest control, may be used more than once
#          (the matched controls come from output/matches.csv, made by match.py)
# gap = (banned mean - controls mean) / pooled standard deviation, balanced if the gap is between -0.1 and 0.1

MATCHING_METHOD = ["M0", "M1", "M2", "reuse"]


# gap between the banned users and the controls of one matching method, for one characteristic
def gap(banned_users, control_users, characteristic_name):
    banned_values = get_characteristic_values(banned_users, characteristic_name)
    control_values = get_characteristic_values(control_users, characteristic_name)
    pooled_sd = math.sqrt((statistics.variance(banned_values) + statistics.variance(control_values)) / 2)
    return (statistics.mean(banned_values) - statistics.mean(control_values)) / pooled_sd


# users who stayed (commented before and after the ban): the ones the effect compares
users = load_user_stats()
banned_users = []
control_users = []
for user in users.values():     # .values(): the User objects of the dictionary
    if user.comments_count_before > 0 and user.comments_count_after > 0:
        if user.group == "banned":
            banned_users.append(user)
        else:
            control_users.append(user)

# ``controls_by_method'' dictionary: matching method -> list of its control users
# (in M1, M2 and reuse, one control per banned user: with reuse, a control used for several
#  banned users is in the list several times, so it counts once per use)
controls_by_method = {"M0": control_users, "M1": [], "M2": [], "reuse": []}
input_file = open("output/matches.csv")
for row in csv.DictReader(input_file):
    controls_by_method[row["matching_method"]].append(users[("baseline", row["control_user"])])
input_file.close()

# ``rows'' list: one list of cells per row (<characteristic>, then the gap of each matching method)
# column titles split over 2 header rows
rows = []
rows.append(["", "M0", "M1", "M2", "M1 = M2"])
rows.append(["characteristic", "(random)", "(greedy)", "(optimal)", "(with reuse)"])
HEADER_ROWS = 2

# ``balanced_count'' dictionary: matching method -> on how many characteristics it is balanced
balanced_count = {}
for method in MATCHING_METHOD:
    balanced_count[method] = 0

for characteristic_name, label in CHARACTERISTICS:
    row = [label]
    for method in MATCHING_METHOD:
        method_gap = gap(banned_users, controls_by_method[method], characteristic_name)
        if abs(method_gap) < 0.1:
            balanced_count[method] += 1
        row.append(str(round(method_gap, 3)))
    rows.append(row)

# last row: on how many of the six characteristics each matching method is balanced
row = ["balanced on"]
for method in MATCHING_METHOD:
    row.append(str(balanced_count[method]) + " of " + str(len(CHARACTERISTICS)))
rows.append(row)

table = format_table(rows, HEADER_ROWS)
note = ("each cell: gap (banned - controls) in standard deviations, balanced if between -0.1 and 0.1\n"
        + str(len(banned_users)) + " banned users; " + str(len(control_users)) + " controls in M0")

output_file = open("output/balance.md", "w")
output_file.write(table + "\n\n" + note + "\n")
output_file.close()
print(table)
print(note)
