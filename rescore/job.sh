#!/bin/bash
#SBATCH --account=def-lahnalaa_gpu
#SBATCH --gres=gpu:nvidia_h100_80gb_hbm3_2g.20gb:1
#SBATCH --cpus-per-task=3
#SBATCH --mem=16G
#SBATCH --time=12:00:00
#SBATCH --output=rescore-%j.out
# on the cluster, from the top folder of the repo, after bash rescore/download.sh:
# test:     sbatch --time=00:20:00 rescore/job.sh toxicity test
# full run: sbatch rescore/job.sh toxicity
# (each full run took 3 h 50 min on a 20 GB slice of an H100)
# (the same with offensive instead of toxicity)
# (a job that runs out of time can be submitted again: it skips the finished months)

module load python/3.11
source ~/toxicity_env/bin/activate
export HF_HUB_OFFLINE=1         # no internet needed: the models are already in data/models
nvidia-smi
python rescore/score_comments.py $1 $2
