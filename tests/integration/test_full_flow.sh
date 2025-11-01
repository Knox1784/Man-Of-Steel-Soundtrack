#!/bin/bash
# Integration Test: Full Runtime Flow
# soundrack CLI の起動 → ステータス確認 → 停止までを検証する

set -euo pipefail

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_path="/tmp/soundtrack_integration.log"
runtime_state="$HOME/.config/man-of-steel-soundtrack/runtime_state.json"
pid_file="$HOME/.config/man-of-steel-soundtrack/soundtrack.pid"

cleanup() {
    echo -e "${YELLOW}Cleaning up...${NC}"
    if [ -f "$pid_file" ]; then
        soundtrack stop --force >/dev/null 2>&1 || true
    fi
    rm -f "$log_path"
    rm -f "$runtime_state"
}

trap cleanup EXIT

echo "========================================="
echo "Integration Test: soundtrack start → status → stop"
echo "========================================="
echo ""

cd "$(dirname "$0")/../.." || exit 1

if [ -f venv/bin/activate ]; then
    source venv/bin/activate
else
    echo -e "${RED}❌ venv not found${NC}"
    exit 1
fi

echo -e "${YELLOW}[1/6] Preparing configuration...${NC}"
mkdir -p ~/.config/man-of-steel-soundtrack
rm -f "$pid_file" "$runtime_state"
soundtrack stop --force >/dev/null 2>&1 || true
echo -e "${GREEN}✅ Clean slate${NC}"
echo ""

echo -e "${YELLOW}[2/6] Running soundtrack init --force${NC}"
soundtrack init --force >/dev/null
test -f ~/.config/man-of-steel-soundtrack/config.json
echo -e "${GREEN}✅ Config initialised${NC}"
echo ""

echo -e "${YELLOW}[3/6] Starting soundtrack (foreground, backgrounded for test)${NC}"
soundtrack start >"$log_path" 2>&1 &
START_PID=$!

# wait up to 30s for runtime_state to appear
for _ in {1..30}; do
    if [ -f "$runtime_state" ]; then
        break
    fi
    sleep 1
done

if [ ! -f "$runtime_state" ]; then
    echo -e "${RED}❌ Runtime state was not created${NC}"
    echo "---- CLI output ----"
    cat "$log_path"
    exit 1
fi
echo -e "${GREEN}✅ Runtime state detected${NC}"
echo ""

echo -e "${YELLOW}[4/6] Checking soundtrack status (JSON)${NC}"
status_json=$(soundtrack status --format json)
echo "$status_json" | grep -q "\"status\": \"running\""
echo -e "${GREEN}✅ Soundtrack reported running${NC}"
echo ""

echo -e "${YELLOW}[5/6] Stopping soundtrack...${NC}"
soundtrack stop >/dev/null
sleep 3

if soundtrack status --format json | grep -q "\"status\": \"running\""; then
    echo -e "${RED}❌ Soundtrack still running after stop${NC}"
    exit 1
fi
echo -e "${GREEN}✅ Soundtrack stopped cleanly${NC}"
echo ""

echo -e "${YELLOW}[6/6] Ensuring background process terminated${NC}"
if ps -p "$START_PID" >/dev/null 2>&1; then
    echo -e "${RED}❌ background process still alive${NC}"
    kill -9 "$START_PID" || true
    exit 1
fi
echo -e "${GREEN}✅ Background process exited${NC}"
echo ""

echo "========================================="
echo -e "${GREEN}✅ Integration test completed successfully${NC}"
echo "========================================="
