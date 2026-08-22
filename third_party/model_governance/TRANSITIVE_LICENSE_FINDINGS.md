# 传递许可证审查结论

审查日期：2026-08-13。政策 revision：`dvi-model-policy-2026-08-13-v1`。

本项目的 `standard_permissive_only` 政策只自动接受 Apache-2.0、BSD-2-Clause、
BSD-3-Clause、ISC、MIT、MIT-0 和 PSF-2.0。直接依赖许可证通过不代表完整运行时通过；
结论以带哈希 lock、实际隔离环境 SBOM 和本文件共同为准。

| distribution | 固定版本 | 上游声明 | 影响 profile | 决策 |
|---|---:|---|---|---|
| `numpy` | 2.3.0 / 2.2.6 | 主许可证 BSD；Linux wheel 许可证文件含 GPL + GCC exception、LGPL 组件 | 全部 | blocked |
| `scipy` | 1.15.3 | 主许可证 BSD；Linux wheel 许可证文件含 GPL + GCC exception、LGPL 组件 | 全部 | blocked |
| `scikit-learn` | 1.7.0 / 1.6.1 | 主许可证 BSD；Linux wheel `COPYING` 含 GPLv3 GCC runtime exception | 全部 | blocked |
| `tqdm` | 4.70.0 | `MPL-2.0 AND MIT` | tabular CPU/GPU、causal | blocked |
| `certifi` | 2026.7.22 | `MPL-2.0` | tabular CPU/GPU | blocked |

上游证据：

- tqdm 官方许可证页：https://tqdm.github.io/licence/
- certifi 固定版本许可证：
  https://github.com/certifi/python-certifi/blob/2026.7.22/LICENSE
- NumPy 2.3.0 许可证：
  https://github.com/numpy/numpy/blob/v2.3.0/LICENSE.txt
- SciPy 1.15.3 许可证：
  https://github.com/scipy/scipy/blob/v1.15.3/LICENSE.txt
- scikit-learn 1.7.0 `COPYING`：
  https://github.com/scikit-learn/scikit-learn/blob/1.7.0/COPYING

处置：

- `predictive_champion_py311` 已移除 SHAP/tqdm，但其 NumPy/SciPy/scikit-learn 实际
  wheel 仍出现超出政策的组件声明，因此也为 `blocked`。
- 四个 profile 及其对应模型均为 `blocked`。运行时 profile 校验会失败关闭；三个已创建
  CPU 环境的 SBOM 与实际 wheel 许可证归档仅作为审计证据保留。classic 的 23 个
  distribution 已完成工程 SPDX 对照，tabular/causal 的原始许可证文件已完整收集但仍为
  `unreviewed`，不能作为法律批准或解除阻断的依据。
- 不允许以实验、shadow 或内部使用名义绕过该门禁。只有公司明确批准相关
  MPL/GPL runtime exception/LGPL 例外，
  才能创建新的治理 revision 并重新进行完整依赖、制品和业务评测。

本结论是项目政策判定，不构成法律意见。所有发行仍须保留实际 wheel 中的版权、
`LICENSE` 和 `NOTICE`，并经过法务复核。
