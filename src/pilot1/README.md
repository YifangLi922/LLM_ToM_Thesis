# pilot1：第一轮 pilot（guideline v1.1）的代码

保留供回溯与对照；Pilot 2 的代码（generation/、fewshot/、review/）不依赖这里。

- 直接运行：`python src/pilot1/<脚本>.py`（脚本开头已把 `src/` 加入 import 路径）。
- 其中读取第一轮**数据**的脚本（如 `compare_f002_versions.py`、`build_f002_v2.py`、`run_pilot_eval.py`、`score_pilot_eval.py`）需要第一轮的 `datasets/generation/pilot_12/`、`results/pilot_eval/` 等文件，这些文件只在分支 `milestone-2-guideline-v1-1` 上，本分支没有。
- v1.1 的 prompt / guideline / 12 条知识池在 `legacy/v1_1/`。
