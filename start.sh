#!/bin/bash
# Man of Steel Soundtrack - Simple startup script
# 使い方: ./start.sh

set -e

echo "🎵 Man of Steel Soundtrack - Starting..."
echo ""

# 環境変数設定
source ~/.ghcup/env 2>/dev/null || true
source venv/bin/activate

# クリーンアップ
echo "🧹 Cleaning up old processes..."
killall -9 sclang 2>/dev/null || true
rm -f ~/.config/man-of-steel-soundtrack/soundtrack.pid

# SuperCollider + SuperDirt起動
echo "🎹 Starting SuperCollider + SuperDirt..."
/Applications/SuperCollider.app/Contents/MacOS/sclang <<'EOF' &
(
s.options.numBuffers = 1024 * 256;
s.options.memSize = 8192 * 32;
s.options.sampleRate = 48000;
s.options.blockSize = 512;

s.waitForBoot {
    "✅ SuperCollider booted".postln;
    ~dirt = SuperDirt(2, s);
    ~dirt.loadSoundFiles;
    ~dirt.start(57120, 0 ! 12);
    "✅ SuperDirt listening on port 57120".postln;
};
)
EOF

SCLANG_PID=$!
echo "SuperCollider PID: $SCLANG_PID"

# SuperDirt起動待機
echo "⏳ Waiting for SuperDirt to initialize (15 seconds)..."
sleep 15

# Soundtrack起動
echo "🎵 Starting soundtrack..."
soundtrack start

# クリーンアップ（Ctrl+C時）
trap "echo ''; echo '🛑 Stopping...'; killall -9 sclang; rm -f ~/.config/man-of-steel-soundtrack/soundtrack.pid; exit" INT TERM
