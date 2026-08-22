# Third-party notices

该清单与 `LICENSE_EVIDENCE.md`、隔离环境 SBOM 一起进入发行审查。版权年份和主体来自
固定源码 revision 或固定模型卡。三个已创建 CPU 环境的实际 wheel 中的 `LICENSE` /
`COPYING` / `NOTICE` 已按文件 SHA-256 收集到 `distribution_licenses/`；任何 lock 或治理
fingerprint 变化都会使供应链检查失败并要求重新收集。只有 classic profile 完成了工程
SPDX 对照；tabular/causal manifest 明确标记 `unreviewed` 与 `legal_approval_status=pending`。

- scikit-learn: Copyright (c) 2007-2024 The scikit-learn developers.
- XGBoost: Copyright (c) 2019 by Contributors.
- TabICL: Copyright (c) 2025, Soda team @ Inria. `src/tabicl/forecast` 包含来自
  TabPFN-TS 的 Apache-2.0 派生代码及 Prior Labs GmbH 版权声明；本项目不使用 forecast
  能力，但发行审查仍保留该声明。
- TabDPT code and weights: © Copyright 2024-2025 The Toronto-Dominion Bank and/or its affiliates.
- DoWhy: Copyright (c) PyWhy contributors. All rights reserved.
- EconML: Copyright (c) PyWhy contributors. Parts of `econml.tree` and `econml.grf`
  derive from scikit-learn code under BSD-3-Clause.
- `tqdm` 4.70.0 (`MPL-2.0 AND MIT`) and `certifi` 2026.7.22 (`MPL-2.0`) are
  retained only in blocked evaluation SBOMs. They are not part of the production champion
  profile; see `TRANSITIVE_LICENSE_FINDINGS.md`.
- NumPy, SciPy and scikit-learn main projects use BSD licenses, but their actual Linux wheel
  license files include GPL with GCC runtime exception and/or LGPL component notices. Under
  this project's no-exception standard-permissive-only policy, the classic profile is also
  blocked; the copied wheel notices are retained in `distribution_licenses/`.
- SHAP is retained only as a blocked candidate dependency. Worker infrastructure dependencies:
  see the generated CycloneDX SBOM and each installed distribution's license metadata.

Apache-2.0、BSD-3-Clause、MIT 的许可结论不覆盖商标、训练数据、专利或上游未披露权利，
也不构成法律意见。
