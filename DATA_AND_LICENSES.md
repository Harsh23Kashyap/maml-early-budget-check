# Data and licenses

| Item | Source | License | In this package |
|---|---|---|---|
| Our scripts, validator, tests and site | this folder | MIT (LICENSE) | yes |
| HowToTrainYourMAMLPytorch | https://github.com/AntreasAntoniou/HowToTrainYourMAMLPytorch at commit 86964701651c06e490271365fedb8789a72ef3f0 | MIT, Copyright (c) 2018 Antreas Antoniou | no; cloned into the shared cache, 11 files pinned by sha256 in environment/upstream.sha256 |
| Omniglot | https://github.com/brendenlake/omniglot (copy shipped inside the code repository above) | MIT, Copyright (c) 2015 Brenden Lake | no images; only run outputs (accuracies, logs) derived from it |
| Paper | https://arxiv.org/abs/1810.09502v3 | arXiv license of the authors | no; cited only |
| Python packages | environment/uv.lock (torch 2.5.1 CPU and others) | each package's own license | no; installed by `uv sync` |
| Site build tools | website/package-lock.json (vite, typescript) | MIT and Apache-2.0 | no; installed by `npm ci` |

No personal data is used. No model weights are downloaded; every model is trained from scratch by the runs.
