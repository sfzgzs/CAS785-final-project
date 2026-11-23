import csv
import random

import numpy
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist

from user import CHARACTERISTICS, get_characteristic_value, load_user_stats

# M1 and M2: every banned user who stayed gets one control from the pool,
# by Mahalanobis distance on the six characteristics
#   M1     greedy: banned users in random order, each takes the closest control still free
#   M2     optimal: the pairs with the smallest total distance, each control used once
#   reuse  each banned user takes the closest control, even if it was taken already
#          (with reuse, greedy and optimal give the same pairs)
# writes output/matches.csv: one row per (matching method, banned user, control)
#
# in the whole file:
# <banned_position>  position of a banned user in ``banned_users'' (= a row of ``distances'')
# <control_position>  position of a control in ``pool'' (= a column of ``distances'')
# ``distances'' table: distances[<banned_position>][<control_position>] -> distance between the two users

random.seed(0)      # fixes the random order of M1, so every run gives the same pairs (for reproducibility)


# ``characteristics_table'': one row per user, one column per characteristic (counts log-scaled, like in the balance check)
# a user with only one comment has no standard deviation of toxicity: counted as 0 (no spread)
def characteristics_table(users_list):
    table = []
    for user in users_list:
        row = []
        for characteristic, characteristic_name in CHARACTERISTICS:
            value = get_characteristic_value(user, characteristic)
            if value is None:
                value = 0.0
            row.append(value)
        table.append(row)
    return numpy.array(table)       # numpy array: a table numpy can do arithmetic on


# M1 (greedy): banned users in random order, each takes the closest control still free
# returns ``controls'' list: <banned_position> -> <control_position> of their control
def match_m1(distances):
    banned_count = len(distances)

    # the order in which banned users pick (shuffled)
    order = list(range(banned_count))
    random.shuffle(order)

    # ``taken'' list: the <control_position>s of the controls already used (empty at the start)
    taken = []

    # ``controls'' list: <banned_position> -> <control_position> of their control (filled in the loop)
    controls = [0] * banned_count

    for banned_position in order:
        # the distances from this banned user to every control
        # (a copy, so that changing it below does not change ``distances'')
        distances_to_controls = distances[banned_position].copy()

        # taken controls must not be picked again: make them infinitely far
        for control_position in taken:
            distances_to_controls[control_position] = numpy.inf

        # the closest control that is still free (argmin: position of the smallest value)
        control_position = distances_to_controls.argmin()

        controls[banned_position] = control_position
        taken.append(control_position)

    return controls


# M2 (optimal): the pairs with the smallest total distance, each control used once (slow: a few minutes)
# returns ``controls'' list: <banned_position> -> <control_position> of their control
def match_m2(distances):
    # linear_sum_assignment (from scipy) finds the pairing with the smallest total;
    # it returns two lists: the banned positions (in order: 0, 1, 2, ...) and the control position of each
    banned_positions, controls = linear_sum_assignment(distances)
    return controls


# with reuse: each banned user takes their closest control, even if it was taken already
# (the same pairs for greedy and optimal)
# returns ``controls'' list: <banned_position> -> <control_position> of their control
def match_with_reuse(distances):
    controls = []
    for banned_position in range(len(distances)):
        controls.append(distances[banned_position].argmin())     # argmin: position of the smallest distance in this row
    return controls


# ``banned_users'': banned users who stayed (commented before and after the ban)
# ``pool'': controls who stayed and never commented in a banned subreddit (the ones we can match with)
banned_users = []
pool = []
for user in load_user_stats().values():
    if user.comments_count_before > 0 and user.comments_count_after > 0:
        if user.group == "banned":
            banned_users.append(user)
        elif not user.commented_in_banned_before:
            pool.append(user)

# the six characteristics of every banned user and every control (one row per user)
banned_table = characteristics_table(banned_users)
pool_table = characteristics_table(pool)

# Mahalanobis distance needs to know how spread out each characteristic is and how they move together
# (the covariance matrix), over all users in both groups
all_table = characteristics_table(banned_users + pool)        # + joins the two lists
covariance = numpy.cov(all_table, rowvar=False)               # rowvar=False: columns are the characteristics
inverse_covariance = numpy.linalg.inv(covariance)             # inv: the inverse of a matrix
distances = cdist(banned_table, pool_table, metric="mahalanobis", VI=inverse_covariance)

# ``matches'' dictionary: matching method -> ``controls'' list (<banned_position> -> <control_position>)
matches = {
    "M1": match_m1(distances),
    "M2": match_m2(distances),
    "reuse": match_with_reuse(distances),
}

# matches saved in (output/matches.csv): one row per (matching method, banned user, their control)
output_file = open("output/matches.csv", "w", newline="")
writer = csv.writer(output_file)
writer.writerow(["matching_method", "banned_user", "control_user", "distance"])
for method in matches:
    controls = matches[method]
    for banned_position in range(len(banned_users)):
        control_position = controls[banned_position]
        writer.writerow([method, banned_users[banned_position].name, pool[control_position].name,
                         distances[banned_position][control_position]])
output_file.close()
print(len(banned_users), "banned users matched from a pool of", len(pool), "controls: output/matches.csv")
