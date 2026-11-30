#!/bin/bash
# on the cluster (Fir, Digital Research Alliance of Canada), run once on the login node,
# from the top folder of the repo (GPU nodes may have no internet): bash rescore/download.sh
# installs the packages, and downloads the two models and the four data zips
set -e      # stop at the first error

# packages (--no-index: use the cluster's own versions; we used torch 2.14.1 and transformers 5.22.2)
module load python/3.11
if [ ! -f ~/toxicity_env/bin/activate ]; then
    virtualenv --no-download ~/toxicity_env
fi
source ~/toxicity_env/bin/activate
pip install --no-index torch transformers

# models
python rescore/download_model.py

# data: only the zip files (score_comments.py reads them without unzipping)
make data/zenodo_14034510/out-before.zip data/zenodo_14034510/out-after.zip data/zenodo_14034510/baseline-before.zip data/zenodo_14034510/baseline-after.zip
