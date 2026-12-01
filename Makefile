.PHONY: all getdata getscores rescore venv users table1 table3 table4 balance match effects resentful scores

# if a command fails (for example a download stops halfway), delete its half-made file,
# so the next ``make'' starts that file again instead of using it
.DELETE_ON_ERROR:

# downloads: each zip is first saved as <name>.zip.part and only renamed to <name>.zip once it is complete,
# so a download that stops halfway never looks finished (run ``make'' again and curl continues it: -C -)
# if a zip is already there, it is not downloaded again: ``make'' just unzips it

# where our two extra scores per comment (toxicity and offensiveness) are published (a release of our GitHub repo)
SCORES_URL = https://github.com/sfzgzs/CAS785-final-project/releases/download/scores-v1

# ``all'': the three comparison tables, balance (RQ1), effects (RQ2), resentful users (RQ3),
# and the check with our two extra scores per comment
# (plain ``make'' runs this, since it's the first target)
all: output/table1_compare.md output/table3.md output/table4.md output/balance.md output/effects.md output/resentful.md output/scores.md

# short names: ``make users'', ``make table1'', ``make table3'', ``make table4'', ``make balance'', ``make match'',
# ``make effects'', ``make resentful'', ``make scores''
users: output/user_stats.csv output/subreddits.csv
table1: output/table1_compare.md
table3: output/table3.md
table4: output/table4.md
balance: output/balance.md
match: output/matches.csv
effects: output/effects.md
resentful: output/resentful.md
scores: output/scores.md

getdata: data/zenodo_14034510/out-before data/zenodo_14034510/out-after data/zenodo_14034510/baseline-before data/zenodo_14034510/baseline-after data/zenodo_14034510/in-before

# ``getscores'': downloads our two extra scores per comment (computed once with ``make rescore'' on a GPU)
getscores: data/scores_toxicity data/scores_offensive

# ---------- Python packages (numpy, scipy) ----------
# a virtual environment: a folder (.venv) with its own Python and the packages from requirements.txt
venv: .venv

.venv: requirements.txt
	python3 -m venv .venv
	.venv/bin/pip install -r requirements.txt
	touch .venv

# ---------- out-before ----------
data/zenodo_14034510/out-before.zip:
	mkdir -p data/zenodo_14034510
	curl -L --fail -C - -o data/zenodo_14034510/out-before.zip.part "https://zenodo.org/records/14034510/files/out-before.zip?download=1"
	mv data/zenodo_14034510/out-before.zip.part data/zenodo_14034510/out-before.zip

data/zenodo_14034510/out-before: data/zenodo_14034510/out-before.zip
	unzip -o data/zenodo_14034510/out-before.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/out-before

# ---------- out-after ----------
data/zenodo_14034510/out-after.zip:
	mkdir -p data/zenodo_14034510
	curl -L --fail -C - -o data/zenodo_14034510/out-after.zip.part "https://zenodo.org/records/14034510/files/out-after.zip?download=1"
	mv data/zenodo_14034510/out-after.zip.part data/zenodo_14034510/out-after.zip

data/zenodo_14034510/out-after: data/zenodo_14034510/out-after.zip
	unzip -o data/zenodo_14034510/out-after.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/out-after

# ---------- baseline-before ----------
data/zenodo_14034510/baseline-before.zip:
	mkdir -p data/zenodo_14034510
	curl -L --fail -C - -o data/zenodo_14034510/baseline-before.zip.part "https://zenodo.org/records/14034510/files/baseline-before.zip?download=1"
	mv data/zenodo_14034510/baseline-before.zip.part data/zenodo_14034510/baseline-before.zip

data/zenodo_14034510/baseline-before: data/zenodo_14034510/baseline-before.zip
	unzip -o data/zenodo_14034510/baseline-before.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/baseline-before

# ---------- baseline-after ----------
data/zenodo_14034510/baseline-after.zip:
	mkdir -p data/zenodo_14034510
	curl -L --fail -C - -o data/zenodo_14034510/baseline-after.zip.part "https://zenodo.org/records/14034510/files/baseline-after.zip?download=1"
	mv data/zenodo_14034510/baseline-after.zip.part data/zenodo_14034510/baseline-after.zip

data/zenodo_14034510/baseline-after: data/zenodo_14034510/baseline-after.zip
	unzip -o data/zenodo_14034510/baseline-after.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/baseline-after

# ---------- in-before ----------
data/zenodo_14034510/in-before.zip:
	mkdir -p data/zenodo_14034510
	curl -L --fail -C - -o data/zenodo_14034510/in-before.zip.part "https://zenodo.org/records/14034510/files/in-before.zip?download=1"
	mv data/zenodo_14034510/in-before.zip.part data/zenodo_14034510/in-before.zip

data/zenodo_14034510/in-before: data/zenodo_14034510/in-before.zip
	unzip -o data/zenodo_14034510/in-before.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/in-before

# ---------- per-user tables ----------
# save_user_stats.py writes both files at once (``&:''), so if either one is missing,
# or the code or the data changed, it runs again
output/user_stats.csv output/subreddits.csv &: code/save_user_stats.py code/user.py data/zenodo_14034510/out-before data/zenodo_14034510/out-after data/zenodo_14034510/baseline-before data/zenodo_14034510/baseline-after data/zenodo_14034510/in-before
	python3 code/save_user_stats.py

# ---------- comparison with the paper ----------
output/table1_compare.md: code/compare_table1.py code/user.py code/utils.py output/user_stats.csv output/subreddits.csv
	python3 code/compare_table1.py

output/table3.md: code/compare_table3.py code/user.py code/utils.py output/user_stats.csv output/subreddits.csv
	python3 code/compare_table3.py

output/table4.md: code/compare_table4.py code/user.py code/utils.py output/user_stats.csv output/subreddits.csv
	python3 code/compare_table4.py

# ---------- balance (RQ1) ----------
output/balance.md: code/balance.py code/user.py code/utils.py output/user_stats.csv output/matches.csv
	python3 code/balance.py

# ---------- effect of the ban (RQ2) ----------
# 1000 resamples for each matching method, so it takes a few minutes
output/effects.md: code/effects.py code/user.py code/utils.py output/user_stats.csv output/matches.csv
	python3 code/effects.py

# ---------- resentful users (RQ3) ----------
output/resentful.md: code/resentful.py code/user.py code/utils.py output/user_stats.csv output/matches.csv
	python3 code/resentful.py

# ---------- the check with our two extra scores per comment ----------
# save_user_scores.py reads the extra scores next to the data (slow, like save_user_stats.py)
output/user_scores.csv: code/save_user_scores.py code/user.py data/scores_toxicity data/scores_offensive data/zenodo_14034510/out-before data/zenodo_14034510/out-after data/zenodo_14034510/baseline-before data/zenodo_14034510/baseline-after
	python3 code/save_user_scores.py

# compare_scores.py: averages and effects with each score and matching method (1000 resamples per score: a few minutes)
output/scores.md: code/compare_scores.py code/user.py code/utils.py output/user_stats.csv output/user_scores.csv output/matches.csv
	python3 code/compare_scores.py

# ---------- matching (M1, M2) ----------
# uses numpy and scipy, so it runs with the Python of the virtual environment (.venv/bin/python)
output/matches.csv: code/match.py code/user.py output/user_stats.csv .venv
	.venv/bin/python code/match.py

# ---------- our two extra scores per comment (downloaded) ----------
# one zip per model, with one file per monthly data file (author,score per comment, in the order of the data)
data/scores_toxicity.zip:
	mkdir -p data
	curl -L --fail -C - -o data/scores_toxicity.zip.part "$(SCORES_URL)/scores_toxicity.zip"
	mv data/scores_toxicity.zip.part data/scores_toxicity.zip

data/scores_toxicity: data/scores_toxicity.zip
	unzip -o data/scores_toxicity.zip -d data
	touch data/scores_toxicity

data/scores_offensive.zip:
	mkdir -p data
	curl -L --fail -C - -o data/scores_offensive.zip.part "$(SCORES_URL)/scores_offensive.zip"
	mv data/scores_offensive.zip.part data/scores_offensive.zip

data/scores_offensive: data/scores_offensive.zip
	unzip -o data/scores_offensive.zip -d data
	touch data/scores_offensive

# ---------- computing the two extra scores again (optional, not part of ``make'') ----------
# needs an NVIDIA GPU: about 4 hours per model on a slice of an H100, much longer without a good GPU
# (to compute them instead of downloading them, delete data/scores_toxicity and data/scores_offensive first:
#  months that already have a scores file are skipped)
# on a Slurm cluster, use rescore/download.sh and rescore/job.sh instead (see the README)
rescore: .venv-rescore data/zenodo_14034510/out-before.zip data/zenodo_14034510/out-after.zip data/zenodo_14034510/baseline-before.zip data/zenodo_14034510/baseline-after.zip
	.venv-rescore/bin/python rescore/download_model.py
	.venv-rescore/bin/python rescore/score_comments.py toxicity
	.venv-rescore/bin/python rescore/score_comments.py offensive

# a second virtual environment, with torch and transformers (large, so only made for ``make rescore'')
.venv-rescore: rescore/requirements.txt
	python3 -m venv .venv-rescore
	.venv-rescore/bin/pip install -r rescore/requirements.txt
	touch .venv-rescore
