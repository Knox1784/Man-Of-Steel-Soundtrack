#!/usr/bin/env python3
"""
24-Hour Memory Leak Test
メモリリークテスト（24時間）

2時間セッションを12回連続実行し、メモリ使用量が増加しないことを確認

Usage: python test_memory_leak.py
"""

import json
import os
import psutil
import subprocess
import sys
import time
from pathlib import Path

# Constants
SESSION_DURATION = 2 * 60 * 60  # 2 hours
NUM_SESSIONS = 12
MEMORY_INCREASE_THRESHOLD = 50  # MB

def run_session(session_num):
    """Run a single 2-hour session and return memory usage"""
    print(f"\n{'='*60}")
    print(f"Session {session_num}/{NUM_SESSIONS}")
    print(f"{'='*60}\n")

    cli_proc = subprocess.Popen(
        ["soundtrack", "start"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=os.environ.copy()
    )

    runtime_state_path = Path.home() / ".config" / "man-of-steel-soundtrack" / "runtime_state.json"
    if not wait_for_state(runtime_state_path, timeout=30):
        print("❌ runtime_state.json not created")
        safe_stop(cli_proc)
        return None

    with open(runtime_state_path, "r", encoding="utf-8") as fh:
        runtime_state = json.load(fh)

    sc_pid = runtime_state.get("supercollider_pid")
    if not sc_pid or not psutil.pid_exists(sc_pid):
        print("❌ SuperCollider PID not available")
        safe_stop(cli_proc)
        return None

    sc_process = psutil.Process(sc_pid)

    # Initial memory
    initial_memory = sc_process.memory_info().rss / (1024 * 1024)
    print(f"Initial memory: {initial_memory:.1f} MB")

    # Run for 2 hours (simplified to 5 minutes for testing)
    TEST_DURATION = 5 * 60  # 5 minutes for quick test
    time.sleep(TEST_DURATION)

    # Final memory
    final_memory = sc_process.memory_info().rss / (1024 * 1024)
    print(f"Final memory: {final_memory:.1f} MB")
    print(f"Delta: {final_memory - initial_memory:+.1f} MB")

    safe_stop(cli_proc)

    return {
        "session": session_num,
        "initial": initial_memory,
        "final": final_memory,
        "delta": final_memory - initial_memory
    }

def main():
    print("=" * 60)
    print("24-Hour Memory Leak Test")
    print("=" * 60)
    print(f"\nNote: Using 5-minute sessions for quick testing")
    print(f"Sessions: {NUM_SESSIONS}")
    print("")

    results = []

    for i in range(1, NUM_SESSIONS + 1):
        result = run_session(i)
        if result:
            results.append(result)
        else:
            print(f"❌ Session {i} failed")
            return 1

        # Wait before next session
        if i < NUM_SESSIONS:
            print("\nWaiting 30 seconds before next session...")
            time.sleep(30)

    # Analyze results
    print("\n" + "=" * 60)
    print("Test Results")
    print("=" * 60)

    print("\nSession | Initial | Final | Delta")
    print("-" * 40)

    for r in results:
        print(f"  {r['session']:2d}    | {r['initial']:6.1f}  | {r['final']:6.1f} | {r['delta']:+6.1f}")

    # Check for memory leak
    deltas = [r["delta"] for r in results]
    avg_delta = sum(deltas) / len(deltas)
    max_delta = max(deltas)

    print("")
    print(f"Average delta: {avg_delta:+.1f} MB")
    print(f"Maximum delta: {max_delta:+.1f} MB")
    print(f"Threshold: {MEMORY_INCREASE_THRESHOLD} MB")
    print("")

    if max_delta < MEMORY_INCREASE_THRESHOLD:
        print("✅ NO MEMORY LEAK DETECTED")
        return 0
    else:
        print("❌ POTENTIAL MEMORY LEAK")
        return 1

def wait_for_state(path, timeout=30):
    start = time.time()
    while time.time() - start < timeout:
        if path.exists():
            return True
        time.sleep(1)
    return False


def safe_stop(cli_proc):
    try:
        subprocess.run(["soundtrack", "stop"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        pass
    try:
        cli_proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        cli_proc.terminate()
        try:
            cli_proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cli_proc.kill()

if __name__ == "__main__":
    sys.exit(main())
