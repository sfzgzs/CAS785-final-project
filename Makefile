.PHONY: all getdata users table1 table3 table4

# ``all'': the three comparison tables (plain ``make'' runs this, since it's the first target)
all: output/table1_compare.md output/table3.md output/table4.md

# short names: ``make users'', ``make table1'', ``make table3'', ``make table4''
users: output/users.csv output/subreddits.csv
table1: output/table1_compare.md
table3: output/table3.md
table4: output/table4.md

getdata: data/zenodo_14034510/out-before data/zenodo_14034510/out-after data/zenodo_14034510/baseline-before data/zenodo_14034510/baseline-after data/zenodo_14034510/in-before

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
# build_users.py writes both files at once (``&:''), so if either one is missing,
# or the script or the data changed, it runs again
output/users.csv output/subreddits.csv &: code/build_users.py data/zenodo_14034510/out-before data/zenodo_14034510/out-after data/zenodo_14034510/baseline-before data/zenodo_14034510/baseline-after data/zenodo_14034510/in-before
	python3 code/build_users.py

# ---------- comparison with the paper ----------
output/table1_compare.md: code/compare_table1.py output/users.csv output/subreddits.csv
	python3 code/compare_table1.py

output/table3.md: code/compare_table3.py output/users.csv output/subreddits.csv
	python3 code/compare_table3.py

output/table4.md: code/compare_table4.py output/users.csv output/subreddits.csv
	python3 code/compare_table4.py
