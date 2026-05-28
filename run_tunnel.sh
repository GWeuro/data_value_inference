#!/usr/bin/env bash
# ==============================================================================
# WSL2 到云端服务器 (VPS) 的 SSH 反向隧道脚本
# ==============================================================================

# 1. 请在此处配置您的云端服务器信息
VPS_USER="root"               # 登录云服务器的用户名
VPS_IP="187.124.225.159"          # 云服务器的公网 IP 
REMOTE_PORT="28080"            # 云服务器上用于映射的端口 (需与 Nginx 代理对应，建议 8080)
LOCAL_PORT="8080"             # WSL2 本地 FastAPI 服务的端口
SSH_KEY_PATH=""               # (可选) 如果您使用私钥文件登录，请填写私钥路径，例如: ~/.ssh/id_rsa

# 2. 检查默认值提醒
if [ "$VPS_IP" = "YOUR_VPS_IP" ]; then
    echo "============================================================"
    echo "⚠️  警告: 请先编辑此脚本 ($0) 将 YOUR_VPS_IP 修改为您的云服务器公网 IP。"
    echo "============================================================"
    exit 1
fi

echo "🚀 正在建立 SSH 反向隧道..."
echo "📍 映射关系: WSL2 localhost:${LOCAL_PORT} <======> 云服务器 ${VPS_IP}:${REMOTE_PORT}"
echo "💡 提示: 云服务器上的 Nginx 只需将流量转发给 localhost:${REMOTE_PORT} 即可。"
echo "🔑 正在连接，可能需要输入云服务器的密码或使用 SSH 密钥..."

# 3. 构造 SSH 命令参数
# 开启网络保活与超时自断机制，防止僵死且在断开后能干净退出
SSH_ARGS="-N -R 127.0.0.1:${REMOTE_PORT}:127.0.0.1:${LOCAL_PORT} -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -o ExitOnForwardFailure=yes -o TCPKeepAlive=yes"
if [ -n "$SSH_KEY_PATH" ]; then
    SSH_ARGS="${SSH_ARGS} -i ${SSH_KEY_PATH}"
fi

# 使用无限循环机制实现断线自动重连，保证隧道永久存活
while true; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 📡 正在建立反向连接通道..."
    ssh ${SSH_ARGS} ${VPS_USER}@${VPS_IP}
    
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ⚠️  检测到通道连接已断开，将在 3 秒后自动重试并尝试重新建立隧道..."
    sleep 3
done
