#!/usr/bin/env bash
# Установка Sales Intelligence на Ubuntu (Oracle Always Free). Запуск из папки проекта: bash deploy/setup.sh
set -euo pipefail

if [ "$(id -u)" -eq 0 ]; then echo "Запускайте от обычного пользователя (ubuntu), не от root"; exit 1; fi

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$HOME/si.env"

sudo apt-get update -y
sudo apt-get install -y python3 curl

if [ ! -f "$ENV_FILE" ]; then
  PASS="$(python3 -c 'import secrets; print(secrets.token_urlsafe(18))')"
  printf 'SI_USER=admin\nSI_PASSWORD=%s\nSI_DB=%s/si.db\n' "$PASS" "$HOME" > "$ENV_FILE"
  chmod 600 "$ENV_FILE"
  echo "Создан $ENV_FILE. Логин: admin  Пароль: $PASS  (сохраните его)"
else
  echo "Найден $ENV_FILE, пароль не меняется"
fi

sed -e "s#^User=.*#User=$USER#" -e "s#^WorkingDirectory=.*#WorkingDirectory=$APP_DIR#" \
    -e "s#^EnvironmentFile=.*#EnvironmentFile=$ENV_FILE#" "$APP_DIR/deploy/si.service" | sudo tee /etc/systemd/system/si.service >/dev/null

ARCH="$(uname -m)"
case "$ARCH" in
  aarch64|arm64) CF=cloudflared-linux-arm64 ;;
  x86_64|amd64)  CF=cloudflared-linux-amd64 ;;
  *) echo "Неизвестная архитектура: $ARCH"; exit 1 ;;
esac
if ! command -v cloudflared >/dev/null; then
  curl -fsSL "https://github.com/cloudflare/cloudflared/releases/latest/download/$CF" -o /tmp/cloudflared
  sudo install -m 755 /tmp/cloudflared /usr/local/bin/cloudflared
fi

sudo tee /etc/systemd/system/si-tunnel.service >/dev/null <<EOF
[Unit]
Description=Cloudflare quick tunnel for Sales Intelligence
After=network-online.target si.service

[Service]
User=$USER
ExecStart=/usr/local/bin/cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable --now si si-tunnel
sleep 12
echo "--- Адрес приложения (HTTPS) ---"
sudo journalctl -u si-tunnel --no-pager | grep -o 'https://[a-z0-9-]*\.trycloudflare\.com' | tail -1 || echo "Адрес пока не появился: sudo journalctl -u si-tunnel | grep trycloudflare"
