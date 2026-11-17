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

## Contents of the repo

- `docs/`: the survey, the proposal, and the slides of the two lightning talks
- `code/`: the code that reproduces the Cima et al. (2025) study (in progress)
- `Makefile`: downloads and unzips the data (`make getdata`)

## References

A. Cerulli, L. Cima, B. Tessa, S. Tardelli, and S. Cresci. 2026. The Big Ban Theory: A Pre- and Post-Intervention Dataset of Online Content Moderation Actions. *Proceedings of the International AAAI Conference on Web and Social Media*, 20(1):2756–2767. https://doi.org/10.1609/icwsm.v20i1.42780

L. Cima, B. Tessa, A. Trujillo, S. Cresci, and M. Avvenuti. 2025. Investigating the heterogeneous effects of a massive content moderation intervention via Difference-in-Differences. *Online Social Networks and Media*, 48:100320. https://doi.org/10.1016/j.osnem.2025.100320
