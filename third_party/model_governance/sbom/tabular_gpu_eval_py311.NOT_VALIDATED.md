# GPU SBOM 未生成

`tabular_gpu_eval_py311` 已有带哈希的 CUDA 12.8 锁文件，但当前 WSL2 主机没有可用的
NVIDIA runtime，无法安装后执行实际环境枚举。因此该 profile 保持
`blocked`：其锁文件同时包含 MPL-2.0 的 `tqdm` 与 `certifi`。
`TABULAR_CHALLENGER_ENABLED=false`，不得进入 evaluation、shadow 或 production。

只有公司明确批准 MPL-2.0 例外并创建新治理 revision 后，才可在目标 GPU 节点执行
`gpu_preflight.py`。通过后使用
`generate_model_sbom.py --profile tabular_gpu_eval_py311` 生成实际环境 SBOM，再提交新的
policy revision 和人工审批。
