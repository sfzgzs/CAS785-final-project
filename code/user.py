import csv
import json
import math
import os
from datetime import datetime, timezone

PATH = "data/zenodo_14034510/"
FOLDERS = ["in-before", "out-before", "out-after", "baseline-before", "baseline-after"]

# weeks are counted from the first day of the data (Dec 1, 2019): days 0-6 are week 0, days 7-13 week 1, ...
FIRST_DAY = datetime(2019, 12, 1, tzinfo=timezone.utc)

# the 15 banned subreddits that Cima et al. (2025) study
BANNED_SUBREDDITS = ["chapotraphouse", "the_donald", "darkhumorandmemes", "consumeproduct",
                     "gendercritical", "thenewright", "soyboys", "shitneoconssay",
                     "debatealtright", "darkjokecentral", "wojak", "hatecrimehoaxes",
                     "ccj2", "imgoingtohellforthis2", "oandaexclusiveforum"]

# the columns of output/user_stats.csv (one row per user)
COLUMNS = ["group", "user", "comments_count_before", "average_toxicity_before", "toxicity_sd_before",
           "weeks_active_before", "subreddits_count_before", "average_score_before",
           "comments_count_after", "average_toxicity_after", "commented_in_banned_before"]

# the six pre-ban characteristics used for balance and matching: (column of user_stats.csv, label)
CHARACTERISTICS = [
    ("comments_count_before", "number of comments"),
    ("weeks_active_before", "weeks with a comment"),
    ("subreddits_count_before", "number of subreddits"),
    ("average_score_before", "average comment score"),
    ("average_toxicity_before", "average toxicity"),
    ("toxicity_sd_before", "standard deviation of toxicity"),
]

# counts are log-scaled (log(1 + x)) so a few very active users don't dominate
LOG_SCALED = ["comments_count_before", "weeks_active_before", "subreddits_count_before"]

# <group>  either the string "baseline" or "banned" (based on the folder the data comes from)
# <author>  author's id from the field "author" in the data record
# <subreddit>  subreddit's name from the field "subreddit" in the data record


# ``User'': one author and their numbers, over their comments outside the banned subreddits
class User:
    def __init__(self, group, name):
        self.group = group
        self.name = name

        # the columns of user_stats.csv (None = no comments in that period)
        self.comments_count_before = 0
        self.average_toxicity_before = None
        self.toxicity_sd_before = None      # standard deviation of the toxicity of their comments (None if fewer than 2)
        self.weeks_active_before = None
        self.subreddits_count_before = None
        self.average_score_before = None
        self.comments_count_after = 0
        self.average_toxicity_after = None
        # ``commented_in_banned_before'' shows the user has commented in a banned subreddit before the ban
        # this is only meaningful for baseline users only (for users from the banned group, it's evacuously true )
        self.commented_in_banned_before = False

        # running totals, only used while reading the raw data (save_user_stats)
        self.total_toxicity_before = 0.0    # sum of the toxicity of the comments before the ban
        self.total_toxicity_squared_before = 0.0    # sum of the squared toxicity (toxicity * toxicity), for the standard deviation
        self.total_score_before = 0         # sum of the scores of the comments before the ban
        self.weeks_before = set()           # weeks with a comment before the ban (a set keeps each week only once)
        self.subreddits_before = set()      # subreddits commented in before the ban
        self.total_toxicity_after = 0.0     # sum of the toxicity of the comments after the ban

    # fills the averages and counts from the running totals
    def compute_stats(self):
        if self.comments_count_before > 0:
            self.average_toxicity_before = self.total_toxicity_before / self.comments_count_before
            self.weeks_active_before = len(self.weeks_before)
            self.subreddits_count_before = len(self.subreddits_before)
            self.average_score_before = self.total_score_before / self.comments_count_before

        # standard deviation from the running sums: with n comments, sum s and sum of squares q,
        # variance = (q - s * s / n) / (n - 1), and the standard deviation is its square root
        # (needs at least 2 comments; max(..., 0) guards against tiny negative numbers from rounding)
        n = self.comments_count_before
        if n >= 2:
            variance = (self.total_toxicity_squared_before - self.total_toxicity_before ** 2 / n) / (n - 1)
            self.toxicity_sd_before = math.sqrt(max(variance, 0.0))
        if self.comments_count_after > 0:   # no comments after: this user left
            self.average_toxicity_after = self.total_toxicity_after / self.comments_count_after

    # one row of user_stats.csv (None is written as an empty cell)
    def row(self):
        return [self.group, self.name, self.comments_count_before, self.average_toxicity_before,
                self.toxicity_sd_before, self.weeks_active_before, self.subreddits_count_before, self.average_score_before,
                self.comments_count_after, self.average_toxicity_after, self.commented_in_banned_before]


# reads the raw data files (slow: one pass over all comments) and writes
# output/user_stats.csv (one row per user) and output/subreddits.csv (one row per (user, subreddit they belong to))
def save_user_stats():
    # ``users'' dictionary: (<group>, <author>) -> User
    users = {}

    # ``subreddit_comments_count'' dictionary: (<group>, <author>, <subreddit>) -> comments count inside that subreddit before the ban
    subreddit_comments_count = {}

    for folder in FOLDERS:
        if folder.startswith("baseline"):
            group = "baseline"
        else:
            group = "banned"

        if folder.endswith("before"):
            period = "before"
        else:
            period = "after"

        folder_path = PATH + folder + "/"

        # sorted(...): the files in the same order on every computer (Dec, Jan, ...), so the users are always saved
        # in the same order, and the random steps later (M1's random order, the resampling) give the same results
        for file_name in sorted(os.listdir(folder_path)):
            if not file_name.startswith(folder):    # skips .DS_Store
                continue

            myfile = open(folder_path + file_name)
            for line in myfile:
                comment = json.loads(line)
                subreddit = comment["subreddit"].lower()

                # in-before: comments inside the banned subreddits, they tell us who belongs to which subreddit
                # (the baseline files have no comments inside r/askreddit, r/worldnews or r/politics)
                if folder == "in-before":
                    key = (group, comment["author"], subreddit)
                    subreddit_comments_count[key] = subreddit_comments_count.get(key, 0) + 1
                    continue

                author = (group, comment["author"])
                if author not in users:
                    users[author] = User(group, comment["author"])
                user = users[author]

                if period == "before":
                    user.comments_count_before += 1
                    user.total_toxicity_before += comment["toxicity"]
                    user.total_toxicity_squared_before += comment["toxicity"] ** 2     # ** 2 : squared
                    user.total_score_before += comment["score"]

                    # the field "time" is in seconds since 1970 (Unix time): turn it into a date first (UTC, like FIRST_DAY)
                    date = datetime.fromtimestamp(comment["time"], timezone.utc)
                    week = (date - FIRST_DAY).days // 7     # // : division without the decimals
                    user.weeks_before.add(week)
                    user.subreddits_before.add(subreddit)
                    if subreddit in BANNED_SUBREDDITS:
                        user.commented_in_banned_before = True
                else:
                    user.comments_count_after += 1
                    user.total_toxicity_after += comment["toxicity"]
            myfile.close()

        print("done:", folder)

    os.makedirs("output", exist_ok=True)

    # aggregate results per author saved in (output/user_stats.csv)
    output_file = open("output/user_stats.csv", "w", newline="")
    writer = csv.writer(output_file)
    writer.writerow(COLUMNS)
    for author in users:
        users[author].compute_stats()
        writer.writerow(users[author].row())
    output_file.close()
    print("number of users:", len(users))

    # helper table 2 (output/subreddits.csv): one row per (author, subreddit they belong to)
    output_file = open("output/subreddits.csv", "w", newline="")
    writer = csv.writer(output_file)
    writer.writerow(["group", "user", "subreddit", "comments_count"])
    for key in subreddit_comments_count:
        group, name, subreddit = key
        writer.writerow([group, name, subreddit, subreddit_comments_count[key]])
    output_file.close()
    print("user-subreddit pairs:", len(subreddit_comments_count))


# empty cell -> None, otherwise the number
def number_or_none(text, kind):
    if text == "":
        return None
    return kind(text)


# reads output/user_stats.csv back (fast) and returns the ``users'' dictionary: (<group>, <author>) -> User
def load_user_stats():
    users = {}
    input_file = open("output/user_stats.csv")
    for row in csv.DictReader(input_file):
        user = User(row["group"], row["user"])
        user.comments_count_before = int(row["comments_count_before"])
        user.average_toxicity_before = number_or_none(row["average_toxicity_before"], float)
        user.toxicity_sd_before = number_or_none(row["toxicity_sd_before"], float)
        user.weeks_active_before = number_or_none(row["weeks_active_before"], int)
        user.subreddits_count_before = number_or_none(row["subreddits_count_before"], int)
        user.average_score_before = number_or_none(row["average_score_before"], float)
        user.comments_count_after = int(row["comments_count_after"])
        user.average_toxicity_after = number_or_none(row["average_toxicity_after"], float)
        user.commented_in_banned_before = (row["commented_in_banned_before"] == "True")
        users[(user.group, user.name)] = user
    input_file.close()
    return users


# the value of one characteristic for one user, log-scaled if it's a count (None if empty)
def get_characteristic_value(user, attribute_name):
    value = getattr(user, attribute_name)       # the attribute of <user> whose name is in <attribute_name>
    if value is not None and attribute_name in LOG_SCALED:
        value = math.log(1 + value)
    return value


# the values of one characteristic for a list of users (empty ones left out, e.g. no standard deviation with one comment)
def get_characteristic_values(users_list, attribute_name):
    values = []
    for user in users_list:
        value = get_characteristic_value(user, attribute_name)
        if value is not None:
            values.append(value)
    return values
