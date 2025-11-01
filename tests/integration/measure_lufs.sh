#!/bin/bash
# LUFS Measurement Script
# ラウドネス測定（LUFS）
#
# このスクリプトは10分間のオーディオを録音し、LUFS（ラウドネス）を測定します
# 目標: -12 to -10 LUFS
#
# Requirements:
#   - sox (brew install sox)
#   - ffmpeg (brew install ffmpeg)
#
# Usage: ./measure_lufs.sh

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "========================================="
echo "LUFS Measurement Test"
echo "========================================="
echo ""

# Check dependencies
echo -e "${YELLOW}Checking dependencies...${NC}"

if ! command -v sox &> /dev/null; then
    echo -e "${RED}❌ sox not found. Install: brew install sox${NC}"
    exit 1
fi

if ! command -v ffmpeg &> /dev/null; then
    echo -e "${RED}❌ ffmpeg not found. Install: brew install ffmpeg${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Dependencies OK${NC}"
echo ""

# Note: This is a placeholder implementation
# macOS audio recording requires additional setup (Audio MIDI Setup, Loopback device)

echo -e "${YELLOW}⚠️  LUFS measurement requires manual setup:${NC}"
echo ""
echo "1. Install BlackHole audio driver:"
echo "   brew install blackhole-2ch"
echo ""
echo "2. Configure Audio MIDI Setup:"
echo "   - Create Multi-Output Device with BlackHole + Speakers"
echo "   - Set as default output"
echo ""
echo "3. Record with sox:"
echo "   sox -d -r 48000 -c 2 /tmp/soundtrack_sample.wav trim 0 600"
echo ""
echo "4. Measure LUFS with ffmpeg:"
echo "   ffmpeg -i /tmp/soundtrack_sample.wav -af loudnorm=print_format=json -f null - 2>&1 | grep 'input_i'"
echo ""
echo "Target: -12 to -10 LUFS"
echo ""
echo -e "${GREEN}✅ Instructions provided${NC}"
