.PHONY: all getdata venv users table1 table3 table4 balance match

# ``all'': the three comparison tables (plain ``make'' runs this, since it's the first target)
all: output/table1_compare.md output/table3.md output/table4.md output/balance.md

# short names: ``make users'', ``make table1'', ``make table3'', ``make table4'', ``make balance'', ``make match''
users: output/user_stats.csv output/subreddits.csv
table1: output/table1_compare.md
table3: output/table3.md
table4: output/table4.md
balance: output/balance.md
match: output/matches.csv

getdata: data/zenodo_14034510/out-before data/zenodo_14034510/out-after data/zenodo_14034510/baseline-before data/zenodo_14034510/baseline-after data/zenodo_14034510/in-before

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
	curl -L -o data/zenodo_14034510/out-before.zip "https://zenodo.org/records/14034510/files/out-before.zip?download=1"

data/zenodo_14034510/out-before: data/zenodo_14034510/out-before.zip
	unzip -o data/zenodo_14034510/out-before.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/out-before

# ---------- out-after ----------
data/zenodo_14034510/out-after.zip:
	mkdir -p data/zenodo_14034510
	curl -L -o data/zenodo_14034510/out-after.zip "https://zenodo.org/records/14034510/files/out-after.zip?download=1"

data/zenodo_14034510/out-after: data/zenodo_14034510/out-after.zip
	unzip -o data/zenodo_14034510/out-after.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/out-after

# ---------- baseline-before ----------
data/zenodo_14034510/baseline-before.zip:
	mkdir -p data/zenodo_14034510
	curl -L -o data/zenodo_14034510/baseline-before.zip "https://zenodo.org/records/14034510/files/baseline-before.zip?download=1"

data/zenodo_14034510/baseline-before: data/zenodo_14034510/baseline-before.zip
	unzip -o data/zenodo_14034510/baseline-before.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/baseline-before

# ---------- baseline-after ----------
data/zenodo_14034510/baseline-after.zip:
	mkdir -p data/zenodo_14034510
	curl -L -o data/zenodo_14034510/baseline-after.zip "https://zenodo.org/records/14034510/files/baseline-after.zip?download=1"

data/zenodo_14034510/baseline-after: data/zenodo_14034510/baseline-after.zip
	unzip -o data/zenodo_14034510/baseline-after.zip -d data/zenodo_14034510 -x '__MACOSX/*'
	touch data/zenodo_14034510/baseline-after

# ---------- in-before ----------
data/zenodo_14034510/in-before.zip:
	mkdir -p data/zenodo_14034510
	curl -L -o data/zenodo_14034510/in-before.zip "https://zenodo.org/records/14034510/files/in-before.zip?download=1"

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

# ---------- matching (M1, M2) ----------
# uses numpy and scipy, so it runs with the Python of the virtual environment (.venv/bin/python)
output/matches.csv: code/match.py code/user.py output/user_stats.csv .venv
	.venv/bin/python code/match.py
