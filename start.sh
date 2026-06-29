#!/bin/bash

# Stop existing processes
echo "=== Stopping existing processes ==="
# Kill process running on port 8000 (aiohttp)
kill -9 $(lsof -t -i:8000) 2>/dev/null || true
# Kill cloudflared
pkill -9 -f "cloudflared" || true

# If not running under systemd, kill old bot.py
if [ -z "$INVOCATION_ID" ]; then
    pkill -9 -f "bot.py" || true
fi
sleep 2

# Remove old logs
rm -f tunnel.log bot.log

echo "=== Starting Cloudflare Tunnel ==="
TUNNEL_URL=""
for attempt in {1..5}; do
    echo "Attempt $attempt to start Cloudflare Tunnel..."
    pkill -9 -f "cloudflared" || true
    rm -f tunnel.log
    
    /usr/local/bin/cloudflared tunnel --url http://localhost:8000 > tunnel.log 2>&1 &
    
    # Wait for URL
    for i in {1..20}; do
        sleep 1
        if [ -f tunnel.log ]; then
            TUNNEL_URL=$(grep -o 'https://[a-zA-Z0-9-]*\.trycloudflare\.com' tunnel.log | head -n 1 || true)
            if [ ! -z "$TUNNEL_URL" ]; then
                break 2
            fi
            if grep -q "1101" tunnel.log 2>/dev/null || grep -q "500 Internal Server Error" tunnel.log 2>/dev/null; then
                echo "Cloudflare returned error 1101/500. Retrying..."
                break
            fi
        fi
    done
    sleep 2
done

if [ -z "$TUNNEL_URL" ]; then
    echo "ERROR: Failed to retrieve Cloudflare tunnel URL."
    echo "Cloudflare log content:"
    cat tunnel.log || true
    exit 1
fi

echo "Success! Tunnel URL: $TUNNEL_URL"

echo "=== Updating .env file ==="
./venv/bin/python -c "
import os
url = '${TUNNEL_URL}'
lines = []
found = False
if os.path.exists('.env'):
    with open('.env', 'r', encoding='utf-8') as f:
        lines = f.readlines()
for i, line in enumerate(lines):
    if line.strip().startswith('WEBAPP_URL='):
        lines[i] = f'WEBAPP_URL={url}\n'
        found = True
        break
if not found:
    lines.append(f'\nWEBAPP_URL={url}\n')
with open('.env', 'w', encoding='utf-8') as f:
    f.writelines(lines)
print('Updated .env with WEBAPP_URL:', url)
"

echo "=== Starting Telegram Bot ==="
if [ -n "$INVOCATION_ID" ]; then
    # Run under systemd: execute bot in the foreground
    exec ./venv/bin/python -u bot.py
else
    # Run manually: run bot in the background
    ./venv/bin/python -u bot.py > bot.log 2>&1 &
    echo "=== Tarot Bot successfully started in background ==="
    echo "Bot logs are saved to bot.log"
    echo "Tunnel logs are saved to tunnel.log"
fi
