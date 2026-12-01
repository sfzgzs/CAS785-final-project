# Does the Control Group Decide the Verdict?

The goal of this project is to reproduce the results of Cima et al. (2025) and to understand whether the results depend heavily on the control group. Cima et al. compare banned users with a baseline group of users sampled at random from three related subreddits that were not banned (r/politics, r/askreddit and r/worldnews). In addition to reproducing the results of Cima et al., we replace the random control group with control users matched to the banned users, first with greedy matching and then with optimal matching, and check whether the results change.

Our matched control users are picked from Cima et al.'s baseline group (the dataset has no other Reddit users). Each matched control group is therefore a subset of their baseline group: the baseline users most similar to the banned users before the ban. We do not add new users; we only change which of the baseline users we compare against.

## Data

We use the Big Ban Theory dataset (Cerulli et al., 2026), available as [Zenodo record 14034510](https://zenodo.org/records/14034510). The data is about 7 GB to download (five zip files) and about 22 GB after unzipping.

To download and unzip the data, run this from the top folder of the repo:

```bash
make getdata
```

This only downloads and unzips the files that are not already in `data/zenodo_14034510/`.

## Two extra scores per comment

The dataset gives each comment a toxicity score from Detoxify. As a check, we scored every comment again with two other published models from Hugging Face:

- `s-nlp/roberta_toxicity_classifier`: the probability that the comment is toxic
- `cardiffnlp/twitter-roberta-base-offensive`: the probability that the comment is offensive

We scored the 43,368,435 comments of `out-before`, `out-after`, `baseline-before` and `baseline-after` (`in-before` is not needed). Computing them needs a GPU (each model took 3 h 50 min on a 20 GB slice of an H100), so they are **not** computed by `make`. Instead, we published them as a [release of this repo](https://github.com/sfzgzs/CAS785-final-project/releases/tag/scores-v1), and

```bash
make getscores
```

downloads them into `data/scores_toxicity/` and `data/scores_offensive/`: one file per monthly data file, with one line per comment (`author,score`) in the same order as the data file. Only the baseline files have a comment id, so we keep the author to check that the two files line up.

To compute them again instead (optional), delete those two folders and run, on a machine with an NVIDIA GPU:

```bash
make rescore
```

It installs `torch` and `transformers` in a second virtual environment (`.venv-rescore`, from `rescore/requirements.txt`), downloads the two models into `data/models/` and the four zip files, and scores the comments straight from the zip files. We ran it on a Slurm cluster (Fir, Digital Research Alliance of Canada) instead, from the top folder of the repo:

```bash
bash rescore/download.sh                          # once, on the login node
sbatch --time=00:20:00 rescore/job.sh toxicity test   # first 20,000 comments, prints the speed
sbatch rescore/job.sh toxicity                    # every comment
sbatch rescore/job.sh offensive
```

Comments longer than 128 tokens are cut to their first 128 tokens. For the offensive model, user names and links are replaced by `@user` and `http` first, as its model card recommends.

## Contents of the repo

- `docs/`: the survey, the proposal, and the slides of the two lightning talks
- `code/`: the code that reproduces the Cima et al. (2025) study (in progress)
- `rescore/`: the code that computed the two extra scores per comment (on a GPU)
- `Makefile`: downloads and unzips the data (`make getdata`), downloads the extra scores (`make getscores`) or computes them again (`make rescore`)

## Use of AI assistants

The scripts in `rescore/` (computing the two extra scores on a Slurm cluster) were written with Claude Code (Anthropic), an AI coding assistant. We did not check the extra scores ourselves. Claude Code also helped write and debug the rest of the code and the Makefile.

## References

A. Cerulli, L. Cima, B. Tessa, S. Tardelli, and S. Cresci. 2026. The Big Ban Theory: A Pre- and Post-Intervention Dataset of Online Content Moderation Actions. *Proceedings of the International AAAI Conference on Web and Social Media*, 20(1):2756–2767. https://doi.org/10.1609/icwsm.v20i1.42780

L. Cima, B. Tessa, A. Trujillo, S. Cresci, and M. Avvenuti. 2025. Investigating the heterogeneous effects of a massive content moderation intervention via Difference-in-Differences. *Online Social Networks and Media*, 48:100320. https://doi.org/10.1016/j.osnem.2025.100320
