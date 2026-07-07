#!/usr/bin/env bash
# ==============================================================================
# WSL2 到云端服务器 (VPS) 的 SSH 反向隧道脚本
# ==============================================================================

# 1. 请在此处配置您的云端服务器信息
VPS_USER="root"               # 登录云服务器 the username
VPS_IP="187.124.225.159"          # 云服务器 the public IP
REMOTE_PORT="28080"            # 云服务器 mapping port (must align with Nginx proxy, recommend 8080)
LOCAL_PORT="8080"             # WSL2 FastAPI backend port
SSH_KEY_PATH=""               # (Optional) SSH key path

# 2. Check defaults
if [ "$VPS_IP" = "YOUR_VPS_IP" ]; then
    echo "============================================================"
    echo "⚠️  Warning: Please edit this script and set your VPS IP."
    echo "============================================================"
    exit 1
fi

echo "🚀 Establishing SSH reverse tunnel..."
echo "📍 Mapping: WSL2 localhost:${LOCAL_PORT} <======> VPS ${VPS_IP}:${REMOTE_PORT}"
echo "💡 Tip: Nginx on the VPS should forward traffic to localhost:${REMOTE_PORT}"
echo "🔑 Connecting..."

# 3. Base SSH arguments
SSH_ARGS="-N -R 127.0.0.1:${REMOTE_PORT}:127.0.0.1:${LOCAL_PORT} -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -o ExitOnForwardFailure=yes -o TCPKeepAlive=yes"
if [ -n "$SSH_KEY_PATH" ]; then
    SSH_ARGS="${SSH_ARGS} -i ${SSH_KEY_PATH}"
fi

# Detect and configure proxy for WSL environments where direct connection fails
if [ -n "$all_proxy" ]; then
    PROXY_ADDR=$(echo "$all_proxy" | cut -d'/' -f3)
elif [ -n "$ALL_PROXY" ]; then
    PROXY_ADDR=$(echo "$ALL_PROXY" | cut -d'/' -f3)
else
    # Fallback: auto-detect WSL host gateway IP and default to SOCKS5 port 10808 (commonly used by v2rayN)
    GATEWAY_IP=$(ip route | grep default | cut -d' ' -f3)
    if [ -n "$GATEWAY_IP" ]; then
        PROXY_ADDR="${GATEWAY_IP}:10808"
    fi
fi

if [ -n "$PROXY_ADDR" ]; then
    PROXY_IP=$(echo "$PROXY_ADDR" | cut -d':' -f1)
    PROXY_PORT=$(echo "$PROXY_ADDR" | cut -d':' -f2)
    # Check if proxy port is open
    if nc -z -w 3 "$PROXY_IP" "$PROXY_PORT" >/dev/null 2>&1; then
        echo "ℹ️  Found active proxy: ${PROXY_ADDR}. Enabling SOCKS5 proxy tunnel for SSH."
        SSH_ARGS="${SSH_ARGS} -o ProxyCommand='nc -X 5 -x ${PROXY_ADDR} %h %p'"
    else
        echo "⚠️  Proxy ${PROXY_ADDR} detected but not reachable. Trying direct connection..."
    fi
fi

# Infinite loop to auto-reconnect on disconnect
while true; do
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] 📡 Connecting..."
    eval ssh ${SSH_ARGS} ${VPS_USER}@${VPS_IP}
    
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ⚠️  Connection disconnected. Reconnecting in 3 seconds..."
    sleep 3
done