"""
Runtime management for the Man of Steel soundtrack CLI.

このモジュールは、`soundtrack start` 実行時に SuperCollider / TidalCycles を起動し、
それぞれのプロセスを監視・制御する役割を担う。
 - SuperCollider: sclang を起動し、`startup.scd` を読み込む
 - TidalCycles: ghci を起動し、専用ランナーを読み込む
 - グレースフルデグレード: いずれかのプロセスが失敗した場合は段階的に機能を無効化

音響初心者向けのイメージ:
「SuperCollider = 壮大な音響ホール」、「TidalCycles = リズムを刻む指揮者」。
どちらかが倒れても最低限のビートは鳴り続けるよう、番人（このモジュール）が常に見守る。
"""

from __future__ import annotations

import json
import logging
import os
import shlex
import shutil
import signal
import subprocess
import threading
import time
from pathlib import Path
from typing import Dict, Optional

from .config import CONFIG_DIR, UserConfig
from .utils import delete_pid_file

RUNTIME_STATE_FILE = CONFIG_DIR / "runtime_state.json"


class ProcessLaunchError(RuntimeError):
    """Raised when a required child process fails to launch."""


class SoundtrackRuntime:
    """
    部分的な DAW のように、SuperCollider / TidalCycles をまとめて起動する管理クラス。

    Attributes:
        config: UserConfig インスタンス
        verbose: 詳細ログ出力フラグ
        supercollider_proc: sclang プロセス
        tidal_proc: ghci/TidalCycles プロセス
        health: 起動状態を示す辞書（SuperCollider/Tidal の生死や警告を記録）

    イメージ:
        - runtime.start(): 指揮者とホールに灯りを点ける作業
        - runtime.stop(): 全ての灯りを消し、静寂に戻す
    """

    def __init__(self, config: UserConfig, verbose: bool = False):
        self.config = config
        self.verbose = verbose
        self.supercollider_proc: Optional[subprocess.Popen] = None
        self.tidal_proc: Optional[subprocess.Popen] = None
        self._stdout_threads: Dict[str, threading.Thread] = {}
        self._stop_event = threading.Event()
        self.health = {
            "supercollider": {"running": False, "warnings": []},
            "tidal": {"running": False, "warnings": []},
        }
        self.logger = logging.getLogger(__name__)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def start(self) -> None:
        """
        SuperCollider / TidalCycles を起動し、ランタイム状態ファイルを作成する。

        Raises:
            ProcessLaunchError: 主要プロセスの起動に失敗した場合
        """
        self.logger.info("Starting soundtrack runtime (SuperCollider + TidalCycles)")
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)

        # SuperCollider は必須。起動できなければ致命的とみなす。
        try:
            self._start_supercollider()
        except ProcessLaunchError as exc:
            self.logger.error(f"SuperCollider failed to start: {exc}")
            self._handle_graceful_degradation(supercollider_failed=True)
            raise

        # TidalCycles は失敗してもフェールセーフで継続する。
        try:
            self._start_tidalcycles()
        except ProcessLaunchError as exc:
            self.logger.warning(f"TidalCycles failed to start. Falling back to SuperCollider-only mode: {exc}")
            self.health["tidal"]["warnings"].append(str(exc))
            self._handle_graceful_degradation()

        self._write_runtime_state()

    def stop(self) -> None:
        """
        起動中の全ての子プロセスを停止し、ランタイム状態ファイルを削除する。
        """
        self.logger.info("Stopping soundtrack runtime...")
        self._stop_event.set()
        self._send_fallback_toggle(False)

        for name, proc in [
            ("TidalCycles", self.tidal_proc),
            ("SuperCollider", self.supercollider_proc),
        ]:
            if proc and proc.poll() is None:
                self.logger.debug(f"Sending SIGTERM to {name} (PID {proc.pid})")
                try:
                    proc.terminate()
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    self.logger.warning(f"{name} did not terminate gracefully. Sending SIGKILL.")
                    proc.kill()
                except Exception as exc:
                    self.logger.error(f"Failed to terminate {name}: {exc}")

        self._cleanup_runtime_state()
        delete_pid_file()
        self.logger.info("Runtime shutdown complete.")

    # ------------------------------------------------------------------
    # SuperCollider
    # ------------------------------------------------------------------

    def _start_supercollider(self) -> None:
        sclang_path = self._resolve_sclang_path()
        startup_script = Path(__file__).resolve().parent.parent / "supercollider" / "startup.scd"

        if not startup_script.exists():
            raise ProcessLaunchError(f"SuperCollider startup script not found: {startup_script}")

        self.logger.info(f"Launching SuperCollider via {sclang_path}")
        self.supercollider_proc = subprocess.Popen(
            [sclang_path, str(startup_script)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        self._consume_stream_async(
            self.supercollider_proc.stdout,
            name="supercollider",
            ready_marker="Man of Steel Soundtrack - SuperCollider ready",
        )

        if not self._wait_for_ready("supercollider", timeout=30):
            self.health["supercollider"]["warnings"].append(
                "SuperCollider did not report ready state within timeout (30s)"
            )
            raise ProcessLaunchError("SuperCollider startup timeout")

        self.health["supercollider"]["running"] = True
        self.logger.info("SuperCollider reported ready.")

    def _resolve_sclang_path(self) -> str:
        candidates = [
            os.environ.get("SCLANG_PATH"),
            "/Applications/SuperCollider.app/Contents/MacOS/sclang",
            "sclang",
        ]

        for candidate in candidates:
            if not candidate:
                continue
            if Path(candidate).is_file():
                return candidate
            # If it's a bare command (no slash), assume it is discoverable on PATH
            if "/" not in candidate:
                return candidate

        raise ProcessLaunchError(
            "sclang executable not found. Set SCLANG_PATH or install SuperCollider."
        )

    # ------------------------------------------------------------------
    # TidalCycles
    # ------------------------------------------------------------------

    def _start_tidalcycles(self) -> None:
        tidal_cmd = self._resolve_tidal_command()
        tidal_runner = Path(__file__).resolve().parent.parent / "tidal" / "Runner.hs"

        if not tidal_runner.exists():
            raise ProcessLaunchError(f"Tidal runner not found: {tidal_runner}")

        self.logger.info(f"Launching TidalCycles via {' '.join(tidal_cmd)}")
        self.tidal_proc = subprocess.Popen(
            tidal_cmd + [str(tidal_runner)],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        self._consume_stream_async(
            self.tidal_proc.stdout,
            name="tidal",
            ready_marker="[SUCCESS] Tidal runner initialised",
        )

        if not self._wait_for_ready("tidal", timeout=30):
            self.health["tidal"]["warnings"].append(
                "TidalCycles runner did not report ready state within timeout (30s)"
            )
            raise ProcessLaunchError("TidalCycles startup timeout")

        self.health["tidal"]["running"] = True
        self.logger.info("TidalCycles runner reported ready.")
        self._send_fallback_toggle(False)

    def _resolve_tidal_command(self) -> list:
        env_cmd = os.environ.get("TIDAL_RUN_CMD")
        if env_cmd:
            return shlex.split(env_cmd)

        # Prefer runghc if available; fallback to stack runghc
        if shutil.which("runghc"):
            return ["runghc"]
        if shutil.which("stack"):
            return ["stack", "runghc"]

        raise ProcessLaunchError(
            "runghc or stack not found. Install GHC/Stack or set TIDAL_RUN_CMD."
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _consume_stream_async(self, stream, name: str, ready_marker: str) -> None:
        """
        子プロセスの stdout を非同期に読み続け、ログへ転送するとともに
        `ready_marker` の検出をトリガーする。
        """
        ready_flag = threading.Event()

        def _reader():
            for line in iter(stream.readline, ""):
                clean = line.rstrip()
                if self.verbose:
                    self.logger.debug(f"[{name}] {clean}")
                if ready_marker in clean:
                    ready_flag.set()
                if self._stop_event.is_set():
                    break
            stream.close()

        t = threading.Thread(target=_reader, daemon=True)
        self._stdout_threads[name] = t
        t.start()
        setattr(self, f"_{name}_ready_flag", ready_flag)

    def _wait_for_ready(self, name: str, timeout: int) -> bool:
        ready_flag: threading.Event = getattr(self, f"_{name}_ready_flag", None)
        if ready_flag is None:
            return False
        return ready_flag.wait(timeout=timeout)

    def _write_runtime_state(self) -> None:
        state = {
            "supercollider_pid": self.supercollider_proc.pid if self.supercollider_proc else None,
            "tidal_pid": self.tidal_proc.pid if self.tidal_proc else None,
            "timestamp": int(time.time()),
            "warnings": {
                "supercollider": self.health["supercollider"]["warnings"],
                "tidal": self.health["tidal"]["warnings"],
            },
        }

        with open(RUNTIME_STATE_FILE, "w", encoding="utf-8") as fh:
            json.dump(state, fh, indent=2)

    def _cleanup_runtime_state(self) -> None:
        try:
            RUNTIME_STATE_FILE.unlink(missing_ok=True)
        except TypeError:
            # Python 3.8互換
            if RUNTIME_STATE_FILE.exists():
                RUNTIME_STATE_FILE.unlink()

    def _handle_graceful_degradation(self, supercollider_failed: bool = False) -> None:
        """
        起動時にどちらかのプロセスが失敗した場合、
        利用できる機能だけでプレイバックを継続させるための処理。

        現状は、SuperCollider が失敗した場合は即座に停止、
        TidalCycles が失敗した場合は SuperCollider のみで
        フェールセーフパターンを再生する（OSC メッセージで切り替え）。
        """
        if supercollider_failed:
            self.logger.critical(
                "SuperCollider could not start. Audio playback is unavailable. Stopping runtime."
            )
            self.stop()
            return

        if self.supercollider_proc and self.supercollider_proc.poll() is None:
            self._send_fallback_toggle(True)
            self.logger.warning(
                "TidalCycles unavailable. Enabled SuperCollider fallback loop (basic drum only)."
            )
        else:
            self.logger.error("SuperCollider process not running. Cannot enable fallback.")

    def _send_fallback_toggle(self, enabled: bool) -> None:
        """
        フォールバックドラムの有効/無効をSuperColliderへ通知。
        """
        try:
            from pythonosc import udp_client

            client = udp_client.SimpleUDPClient("127.0.0.1", 57120)
            client.send_message("/fallback/enable", 1 if enabled else 0)
        except Exception as exc:
            self.logger.debug(f"Failed to send fallback toggle OSC: {exc}")


def read_runtime_state() -> Optional[Dict[str, int]]:
    """
    runtime_state.json を読み込み、現在の子プロセス PID を返す。

    Returns:
        dict または None
    """
    if not RUNTIME_STATE_FILE.exists():
        return None

    try:
        with open(RUNTIME_STATE_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError:
        return None
