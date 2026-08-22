# 模型权重与模型卡证据

检索日期：2026-08-13。权重下载只允许通过 `scripts/promote_model_artifact.py`，该工具按
`artifacts.yml` 中固定 revision、文件大小和 SHA-256 验证后原子提升；运行时禁止联网下载。

| 权重 | 固定 revision | 模型卡 / 许可证证据 | 本地结论 |
|---|---|---|---|
| TabICL classifier/regressor v2 2026-02-12 | `4dcd344ece2c00be9e831fdd35bed57b5ad83e19` | https://huggingface.co/jingang/TabICL/tree/4dcd344ece2c00be9e831fdd35bed57b5ad83e19 | 仓库与模型卡声明 BSD-3-Clause；运行时因 MPL-2.0 传递依赖已 `blocked`，不得下载或评测。 |
| TabDPT 1.2（推荐评测）与 1.1（交叉核验） | `4462ffbd1d8dea25d4862d30beed4b70cd596ae5` | https://huggingface.co/Layer6/TabDPT/tree/4462ffbd1d8dea25d4862d30beed4b70cd596ae5 | 两份权重均纳入固定大小与 SHA-256 清单；模型卡声明 Apache-2.0。运行时因 MPL-2.0 传递依赖已 `blocked`，不得下载或评测。 |

排除项包括 LimiX、TabPFN 全系列、RealTabPFN、Google TabFM 及动态 AutoGluon
preset。即使后续上游许可证变化，也不能自动解除本项目 `blocked.yml`；必须产生新的
policy revision、法务复核记录、固定哈希和人工批准。
