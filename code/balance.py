import math
import statistics

from user import CHARACTERISTICS, get_characteristic_values, load_user_stats
from utils import format_table

# RQ1 for M0: before the ban, how similar are Cima et al.'s controls to the banned users?
# gap = (banned mean - controls mean) / pooled standard deviation, balanced if the gap is between -0.1 and 0.1

# users who stayed (commented before and after the ban): the ones the effect compares
banned_users = []
control_users = []
for user in load_user_stats().values():     # .values(): the User objects of the dictionary
    if user.comments_count_before > 0 and user.comments_count_after > 0:
        if user.group == "banned":
            banned_users.append(user)
        else:
            control_users.append(user)

rows = [["characteristic", "gap (banned - controls)", "balanced?"]]
for characteristic_name, label in CHARACTERISTICS:
    banned_values = get_characteristic_values(banned_users, characteristic_name)
    control_values = get_characteristic_values(control_users, characteristic_name)

    pooled_sd = math.sqrt((statistics.variance(banned_values) + statistics.variance(control_values)) / 2)
    gap = (statistics.mean(banned_values) - statistics.mean(control_values)) / pooled_sd

    balanced = "no"
    if abs(gap) < 0.1:
        balanced = "yes"
    rows.append([label, str(round(gap, 3)), balanced])

table = format_table(rows)
note = str(len(banned_users)) + " banned users and " + str(len(control_users)) + " controls who stayed"

output_file = open("output/balance_m0.md", "w")
output_file.write(table + "\n\n" + note + "\n")
output_file.close()
print(table)
print(note)
