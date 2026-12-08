# Paper selection

Speed-first selection (quick depth): the first candidate was gated before any other was examined, and it passed, so the second candidate was not assessed.

## Candidate 1: How to train your MAML

- Venue and year: ICLR 2019 (arXiv 1810.09502v3, 5 Mar 2019)
- Authors: Antreas Antoniou (University of Edinburgh), Harrison Edwards (OpenAI, University of Edinburgh), Amos Storkey (University of Edinburgh). Storkey is last author. Authorship and affiliations checked on the arXiv API record and the PDF title block.
- Open access: https://arxiv.org/abs/1810.09502v3
- Code: https://github.com/AntreasAntoniou/HowToTrainYourMAMLPytorch, commit 86964701651c06e490271365fedb8789a72ef3f0. LICENSE file read: MIT, "Copyright (c) 2018 Antreas Antoniou".
- Data: Omniglot, shipped inside the code repository (datasets/omniglot_dataset, images_background and images_evaluation). Upstream Omniglot at https://github.com/brendenlake/omniglot, LICENSE file read: MIT, "Copyright (c) 2015 Brenden Lake". Mini-ImageNet is not needed.

### Feasibility gate

- Authorship: pass (Storkey is an author, Edinburgh affiliation on the paper).
- Access: pass (arXiv PDF, 11 pages).
- Artifact: pass. PyTorch code with per-experiment JSON configs; the MAML and MAML++ configs for Omniglot 20-way 1-shot differ in exactly three flags (learnable per-layer per-step inner learning rates, per-step batch norm statistics, multi-step loss). The code falls back to CPU when CUDA is absent (few_shot_learning_system.py lines 73 to 81, utils/parser_utils.py line 76). Dependencies are pip-installable (torch, numpy, pillow, tqdm, opencv-python, scipy, matplotlib); the conda install.sh is not needed and the pbzip2 and pydrive pieces serve Mini-ImageNet only.
- Data: pass (public, MIT, already in the shallow clone, 136 MB, kept in the shared cache).
- Compute fit: conditional pass. The paper trains 150 epochs of 500 iterations with 3 seeds per arm on a GPU; that does not fit. The JSON configs expose total_epochs, total_iter_per_epoch and num_evaluation_tasks, so a scaled run is a config change, not a code change. Planned scale: Omniglot 20-way 1-shot, 28x28, the paper's 4-stage 64-filter network, 5 inner steps, task batch 8, about 300 outer iterations per arm, 200 evaluation tasks. Per-iteration CPU time is not measured yet (unrun); the conservative assumption is up to 1 s per iteration, about 5 minutes per arm and about 10 minutes for both arms, within the 15-minute budget per pass. If the first timed iterations exceed that, iterations are cut before anything else is changed.
- Scale: the paper's headline gap (Table 1, MAML 91.27% vs MAML++ 97.65%, 20-way 1-shot) is a full-training number and will not be reached at 300 iterations. The paper also claims faster convergence and better stability for MAML++ (Figure 1, Section 4.3), which is the property a short run can test. The effect at this scale is an open question, not a promise.
- Avoided: Table 3 is a wall-clock timing study; it is not a reproduction target.

### Substance scores

- Scientific value (30): 22. MAML++ is a widely used baseline for gradient-based meta-learning; its ablation separates which fix matters.
- Centrality (25): 22. Few-shot meta-learning is one of Storkey's core lines, and he is an author.
- Headroom (20): 13. Per-fix contributions at small compute, and the stability claim across seeds, are untested in the paper beyond Figure 1's 3 seeds.
- Scale invariance (15): 8. Convergence speed should show early; final accuracy will not.
- Application and fit (10): 8. Small CPU experiment, pip code, public data.
- Total: 73 of 100.

## Candidate 2: Towards a Neural Statistician

- Edwards and Storkey, ICLR 2017 (arXiv 1606.02185, cited in the paper above). Named as the fallback only; not gated or scored because candidate 1 passed.

## Chosen paper

Chosen paper: How to train your MAML (Antoniou, Edwards, Storkey, ICLR 2019). It passed the gate first, with MIT code and MIT data, a pip install, and a primary comparison (MAML vs MAML++ on Omniglot 20-way 1-shot) that can be run at reduced iterations on a CPU. The main risk is scale: the comparison tests convergence speed in a short budget, not the paper's final accuracies.
