import csv
import json
import os
from datetime import datetime, timezone

PATH = "data/zenodo_14034510/"
FOLDERS = ["in-before", "out-before", "out-after", "baseline-before", "baseline-after"]

# weeks are counted from the first day of the data (Dec 1, 2019): days 0-6 are week 0, days 7-13 week 1, ...
FIRST_DAY = datetime(2019, 12, 1, tzinfo=timezone.utc)

# <group>  either the string "baseline" or "banned" (based on the folder the data comes from)
# <author>  author's id from the field "author" in the data record
# <subreddit>  subreddit's name from the field "subreddit" in the data record


# ``User'': running totals for one author, over their comments outside the banned subreddits
# (the averages are worked out at the end, from the totals)
class User:
    def __init__(self):
        self.comments_count_before = 0
        self.total_toxicity_before = 0.0    # sum of the toxicity of the comments before the ban
        self.total_score_before = 0         # sum of the scores of the comments before the ban
        self.weeks_before = set()           # weeks with a comment before the ban (a set keeps each week only once)
        self.subreddits_before = set()      # subreddits commented in before the ban
        self.comments_count_after = 0
        self.total_toxicity_after = 0.0     # sum of the toxicity of the comments after the ban

    # average toxicity before the ban ("" if no comments before)
    def average_toxicity_before(self):
        if self.comments_count_before == 0:
            return ""
        return self.total_toxicity_before / self.comments_count_before

    # average score before the ban ("" if no comments before)
    def average_score_before(self):
        if self.comments_count_before == 0:
            return ""
        return self.total_score_before / self.comments_count_before

    # average toxicity after the ban ("" if no comments after: this user left)
    def average_toxicity_after(self):
        if self.comments_count_after == 0:
            return ""
        return self.total_toxicity_after / self.comments_count_after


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

    for file_name in os.listdir(folder_path):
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
                users[author] = User()
            user = users[author]

            if period == "before":
                user.comments_count_before += 1
                user.total_toxicity_before += comment["toxicity"]
                user.total_score_before += comment["score"]

                # the field "time" is in seconds since 1970 (Unix time): turn it into a date first (UTC, like FIRST_DAY)
                date = datetime.fromtimestamp(comment["time"], timezone.utc)
                week = (date - FIRST_DAY).days // 7     # // : division without the decimals
                user.weeks_before.add(week)
                user.subreddits_before.add(subreddit)
            else:
                user.comments_count_after += 1
                user.total_toxicity_after += comment["toxicity"]
        myfile.close()

    print("done:", folder)

os.makedirs("output", exist_ok=True)

# aggregate results per author saved in (output/users.csv)
output_file = open("output/users.csv", "w", newline="")
writer = csv.writer(output_file)
writer.writerow(["group", "user", "comments_count_before", "average_toxicity_before",
                 "weeks_active_before", "subreddits_count_before", "average_score_before",
                 "comments_count_after", "average_toxicity_after"])

for author in users:
    group, name = author
    user = users[author]

    if user.comments_count_before > 0:
        weeks_active_before = len(user.weeks_before)
        subreddits_count_before = len(user.subreddits_before)
    else:
        weeks_active_before = ""    # no comments before
        subreddits_count_before = ""

    writer.writerow([group, name, user.comments_count_before, user.average_toxicity_before(),
                     weeks_active_before, subreddits_count_before, user.average_score_before(),
                     user.comments_count_after, user.average_toxicity_after()])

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
