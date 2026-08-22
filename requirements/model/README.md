# 隔离模型环境

模型依赖不进入 Web 主环境。三个 profile 均固定为 Python 3.11、Linux x86_64，并由
`backend/app/resources/model_governance/allowlist.yml` 约束直接依赖版本。

生成锁文件：

```bash
uv pip compile requirements/model/predictive-champion.in \
  --python-version 3.11 --python-platform x86_64-manylinux_2_31 \
  --generate-hashes --output-file requirements/model/predictive-champion.lock
uv pip compile requirements/model/tabular-eval.in \
  --python-version 3.11 --python-platform x86_64-manylinux_2_31 \
  --torch-backend cpu --generate-hashes \
  --output-file requirements/model/tabular-eval.lock
uv pip compile requirements/model/tabular-gpu-eval.in \
  --python-version 3.11 --python-platform x86_64-manylinux_2_31 \
  --torch-backend cu128 --generate-hashes \
  --output-file requirements/model/tabular-gpu-eval.lock
uv pip compile requirements/model/causal-eval.in \
  --python-version 3.11 --python-platform x86_64-manylinux_2_31 \
  --generate-hashes --output-file requirements/model/causal-eval.lock
```

安装时使用 `--require-hashes --no-deps`，运行时设置 `HF_HUB_OFFLINE=1`、
`TRANSFORMERS_OFFLINE=1`。TabICL 必须传 `model_path` 和
`allow_auto_download=False`，TabDPT 必须传 `model_weight_path`；制品只能由
`scripts/promote_model_artifact.py` 在显式网络维护窗口中提升。
