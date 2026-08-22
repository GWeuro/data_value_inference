# 第三方代码许可证证据

检索日期：2026-08-13。所有 URL 固定到源码 commit；构建/法务复核须以对应上游原文和
发行包内 `LICENSE` / `NOTICE` 为准。本目录的通用许可证文本不替代版权声明。

| 组件 | 固定版本 / commit | 声明 | 上游许可证快照 |
|---|---|---|---|
| scikit-learn | 1.7.0 / `5194440b5d41e73ff436c45e35aa1476223f753c` | BSD-3-Clause | https://raw.githubusercontent.com/scikit-learn/scikit-learn/5194440b5d41e73ff436c45e35aa1476223f753c/COPYING |
| XGBoost | 3.1.3 / `2ac59440c9e2c42ede340bee553de07db1e0956d` | Apache-2.0 | https://raw.githubusercontent.com/dmlc/xgboost/2ac59440c9e2c42ede340bee553de07db1e0956d/LICENSE |
| TabICL | 2.1.1 / `59a957cd644be4e1f2e1582757203ecbd630afa2` | BSD-3-Clause；forecast 子目录另含 Apache-2.0 派生声明 | https://raw.githubusercontent.com/soda-inria/tabicl/59a957cd644be4e1f2e1582757203ecbd630afa2/LICENSE |
| TabDPT | 1.2.0 / `9cfb05e0a6bc380ae6c99c08adc8d50dacd4f246` | Apache-2.0 | https://raw.githubusercontent.com/layer6ai-labs/TabDPT-inference/9cfb05e0a6bc380ae6c99c08adc8d50dacd4f246/LICENSE |
| DoWhy | 0.14 / `178ecc9c690a02f2801c1f70da2695f5744186cc` | MIT | https://raw.githubusercontent.com/py-why/dowhy/178ecc9c690a02f2801c1f70da2695f5744186cc/LICENSE |
| EconML | 0.16.0 / `8e80e89a0fef058b219e2754bb4ed551e5df52c7` | MIT | https://raw.githubusercontent.com/py-why/EconML/8e80e89a0fef058b219e2754bb4ed551e5df52c7/LICENSE |
| SHAP | 0.48.0 / `ea9e71f4a56d67d7b362d6d2eb9c7871169de5e7` | MIT | https://raw.githubusercontent.com/shap/shap/ea9e71f4a56d67d7b362d6d2eb9c7871169de5e7/LICENSE |

以上是直接依赖证据，不代表运行时整体通过。锁文件审查发现 `tqdm` 4.70.0 声明为
`MPL-2.0 AND MIT`，`certifi` 2026.7.22 声明为 `MPL-2.0`；它们超出本项目的标准宽松
许可证政策。进一步检查实际 wheel 后，NumPy、SciPy、scikit-learn 的许可证文件还记录
GPL + GCC runtime exception 或 LGPL 组件声明。严格政策无例外时，经典 profile 也必须
失败关闭，详见 `TRANSITIVE_LICENSE_FINDINGS.md`。

生产发行必须从已锁定 wheel 生成 SBOM，并把发行包中的版权、`LICENSE` 和 `NOTICE`
原样收集到制品中。BSD、MIT、Apache-2.0 可降低商业使用风险，但不构成法律意见，
也不覆盖训练数据、商标、专利和第三方依赖风险。
