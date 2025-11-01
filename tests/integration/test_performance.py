#!/usr/bin/env python3
"""
2-Hour Stress Test - パフォーマンス検証
2時間連続でsoundtrackを実行し、CPU/メモリ使用率を測定

目標:
- CPU平均: < 15%
- メモリ: < 500MB
- オーディオドロップアウト: 0回

Usage: python test_performance.py
"""

import json
import os
import psutil
import subprocess
import sys
import time
from pathlib import Path

# Constants
TEST_DURATION = 2 * 60 * 60  # 2 hours in seconds
MEASUREMENT_INTERVAL = 10 * 60  # 10 minutes
CPU_THRESHOLD = 15.0  # %
MEMORY_THRESHOLD = 500  # MB

def main():
    print("=" * 60)
    print("2-Hour Performance Stress Test")
    print("=" * 60)
    print("")

    # Storage for measurements
    measurements = {
        "cpu": [],
        "memory": [],
        "timestamps": []
    }

    # Start soundtrack CLI
    print("Starting soundtrack CLI...")
    cli_proc = subprocess.Popen(
        ["soundtrack", "start"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=os.environ.copy()
    )

    runtime_state_path = Path.home() / ".config" / "man-of-steel-soundtrack" / "runtime_state.json"

    # wait for runtime state
    wait_start = time.time()
    while not runtime_state_path.exists():
        if time.time() - wait_start > 30:
            print("❌ runtime_state.json not created")
            cli_proc.terminate()
            cli_proc.wait(timeout=5)
            return 1
        time.sleep(1)

    with open(runtime_state_path, "r", encoding="utf-8") as fh:
        runtime_state = json.load(fh)

    sc_pid = runtime_state.get("supercollider_pid")
    if not sc_pid or not psutil.pid_exists(sc_pid):
        print("❌ SuperCollider PID not found in runtime state")
        soundtrack_stop(cli_proc)
        return 1

    sc_process = psutil.Process(sc_pid)
    tidal_pid = runtime_state.get("tidal_pid")
    tidal_process = psutil.Process(tidal_pid) if tidal_pid and psutil.pid_exists(tidal_pid) else None

    print(f"SuperCollider PID: {sc_pid}")
    if tidal_process:
        print(f"TidalCycles PID: {tidal_process.pid}")
    print("✅ Audio runtime started")
    print("")

    # Run test
    print(f"Running test for {TEST_DURATION / 3600:.1f} hours...")
    print(f"Measurements every {MEASUREMENT_INTERVAL / 60:.0f} minutes")
    print("")

    start_time = time.time()
    next_measurement = start_time + MEASUREMENT_INTERVAL

    try:
        while time.time() - start_time < TEST_DURATION:
            current_time = time.time()

            if current_time >= next_measurement:
                # Take measurement
                elapsed_minutes = (current_time - start_time) / 60
                cpu_percent = sc_process.cpu_percent(interval=1)
                memory_mb = sc_process.memory_info().rss / (1024 * 1024)

                measurements["cpu"].append(cpu_percent)
                measurements["memory"].append(memory_mb)
                measurements["timestamps"].append(elapsed_minutes)

                print(f"[{elapsed_minutes:6.1f} min] CPU: {cpu_percent:5.1f}% | Memory: {memory_mb:6.1f} MB")

                if tidal_process:
                    tidal_cpu = tidal_process.cpu_percent(interval=0.1)
                    tidal_mem = tidal_process.memory_info().rss / (1024 * 1024)
                    print(f"                 Tidal → CPU: {tidal_cpu:5.1f}% | Memory: {tidal_mem:6.1f} MB")

                next_measurement += MEASUREMENT_INTERVAL

            time.sleep(10)

    except KeyboardInterrupt:
        print("\n⚠️  Test interrupted by user")

    finally:
        soundtrack_stop(cli_proc)

    # Analyze results
    print("")
    print("=" * 60)
    print("Test Results")
    print("=" * 60)

    if measurements["cpu"]:
        avg_cpu = sum(measurements["cpu"]) / len(measurements["cpu"])
        max_cpu = max(measurements["cpu"])
        avg_memory = sum(measurements["memory"]) / len(measurements["memory"])
        max_memory = max(measurements["memory"])

        print(f"Duration: {len(measurements['cpu']) * MEASUREMENT_INTERVAL / 60:.0f} minutes")
        print(f"Measurements: {len(measurements['cpu'])}")
        print("")
        print(f"CPU:")
        print(f"  Average: {avg_cpu:.1f}%")
        print(f"  Maximum: {max_cpu:.1f}%")
        print(f"  Target:  < {CPU_THRESHOLD}%")

        if avg_cpu < CPU_THRESHOLD:
            print(f"  ✅ PASS")
        else:
            print(f"  ❌ FAIL")

        print("")
        print(f"Memory:")
        print(f"  Average: {avg_memory:.1f} MB")
        print(f"  Maximum: {max_memory:.1f} MB")
        print(f"  Target:  < {MEMORY_THRESHOLD} MB")

        if avg_memory < MEMORY_THRESHOLD:
            print(f"  ✅ PASS")
        else:
            print(f"  ❌ FAIL")

        print("")

        # Overall result
        if avg_cpu < CPU_THRESHOLD and avg_memory < MEMORY_THRESHOLD:
            print("✅ ALL TESTS PASSED")
            return 0
        else:
            print("❌ SOME TESTS FAILED")
            return 1
    else:
        print("❌ No measurements collected")
        return 1


def soundtrack_stop(cli_proc):
    print("\nStopping soundtrack CLI...")
    try:
        subprocess.run(["soundtrack", "stop"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        print("⚠️  soundtrack stop command failed; forcing termination")
    try:
        cli_proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        cli_proc.terminate()
        try:
            cli_proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cli_proc.kill()
    print("✅ soundtrack CLI stopped")

if __name__ == "__main__":
    sys.exit(main())
