#!/usr/bin/env bash
# ==============================================================================
# DVI 服务自动化后台守护管理系统 (Systemd User Space)
# ==============================================================================

SERVICE_DIR="${HOME}/.config/systemd/user"
mkdir -p "${SERVICE_DIR}"

echo "🧹 1. 正在清理旧的手动运行进程（释放端口占用）..."
pkill -f uvicorn || true
pkill -f "ssh -N -R" || true

echo "⚙️  2. 正在生成 Systemd 用户服务配置文件..."

# 写入 Backend 服务配置文件
cat <<EOF > "${SERVICE_DIR}/dvi-backend.service"
[Unit]
Description=Data Value Inference FastAPI Backend
After=network.target

[Service]
Type=simple
WorkingDirectory=/home/gawain/projects/data_value_inference/03_code/app
Environment=PYTHONPATH=/home/gawain/projects/data_value_inference/03_code/app/backend
ExecStart=/home/gawain/anaconda3/envs/data_value_inference/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8080
Restart=always
RestartSec=3

[Install]
WantedBy=default.target
EOF

# 写入 Tunnel 服务配置文件
cat <<EOF > "${SERVICE_DIR}/dvi-tunnel.service"
[Unit]
Description=Data Value Inference SSH Reverse Tunnel
After=network.target dvi-backend.service

[Service]
Type=simple
WorkingDirectory=/home/gawain/projects/data_value_inference/03_code/app
ExecStart=/bin/bash /home/gawain/projects/data_value_inference/03_code/app/run_tunnel.sh
Restart=always
RestartSec=3

[Install]
WantedBy=default.target
EOF

echo "🔄 3. 正在加载并重载 Systemd 配置..."
systemctl --user daemon-reload

echo "🚀 4. 开启服务自启动并立即启动当前服务..."
systemctl --user enable dvi-backend.service
systemctl --user start dvi-backend.service

systemctl --user enable dvi-tunnel.service
systemctl --user start dvi-tunnel.service

echo "🔒 5. 开启用户会话驻留 (让服务在 WSL2 启动/终端关闭时依然在后台永久运行)..."
loginctl enable-linger || true

echo "======================================================================"
echo "🎉 恭喜！DVI 服务的系统守护级部署已全部完成！"
echo "👉 后端服务状态: systemctl --user status dvi-backend.service"
echo "👉 隧道连接状态: systemctl --user status dvi-tunnel.service"
echo "👉 查看后端实时日志: journalctl --user -u dvi-backend.service -f"
echo "👉 查看隧道实时日志: journalctl --user -u dvi-tunnel.service -f"
echo "======================================================================"
