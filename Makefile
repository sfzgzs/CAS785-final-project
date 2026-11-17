.PHONY: getdata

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

