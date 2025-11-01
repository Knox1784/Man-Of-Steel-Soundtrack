"""
Man of Steel Soundtrack - Main CLI Entry Point
メインCLIエントリポイント

このファイルは、`soundtrack`コマンドのすべてのサブコマンドを定義します：
- soundtrack init        : 初期設定（設定ファイル作成）
- soundtrack start       : サウンドトラック起動
- soundtrack stop        : サウンドトラック停止
- soundtrack status      : ステータス表示
- soundtrack validate-config : 設定ファイル検証

CLIフレームワークとして`click`を使用し、ユーザーフレンドリーなコマンドラインインターフェースを提供します。
"""

import os
import signal
import time
import click
import logging
from pathlib import Path
from typing import Optional

from .utils import setup_logging, is_process_running
from .config import load_config, save_config, UserConfig, validate_config, CONFIG_DIR, CONFIG_FILE
from . import __version__
from .runtime import SoundtrackRuntime, ProcessLaunchError, read_runtime_state


# ==================== Main CLI Group ====================
# メインCLIグループ

@click.group()
@click.version_option(version=__version__, prog_name="Man of Steel Soundtrack")
@click.option(
    '--verbose', '-v',
    is_flag=True,
    help='詳細ログ出力を有効化（DEBUGレベル） / Enable verbose logging (DEBUG level)'
)
@click.option(
    '--config', '-c',
    type=click.Path(exists=False, path_type=Path),
    default=None,
    help=f'設定ファイルパス / Configuration file path (default: {CONFIG_FILE})'
)
@click.pass_context
def cli(ctx, verbose: bool, config: Optional[Path]):
    """
    Man of Steel風シネマティック・アンビエント音源システム

    映画「Man of Steel」のHans Zimmerサウンドトラックに着想を得た、
    2時間連続のシネマティック・アンビエント音源生成システム。

    \b
    使用例 / Examples:
        soundtrack init                   # 初期設定
        soundtrack start                  # 起動（デフォルト設定）
        soundtrack start --daemon         # バックグラウンド起動
        soundtrack status                 # ステータス確認
        soundtrack stop                   # 停止
        soundtrack validate-config        # 設定ファイル検証

    \b
    詳細ドキュメント / Documentation:
        README.md              - プロジェクト概要
        quickstart.md          - セットアップガイド（30分）
        docs/TROUBLESHOOTING.md - トラブルシューティング
    """
    # ログシステムセットアップ / Setup logging system
    setup_logging(verbose=verbose)

    # コンテキストオブジェクトに設定を保存（各サブコマンドで使用）
    # Store configuration in context object for use by subcommands
    ctx.ensure_object(dict)
    ctx.obj['config_path'] = config
    ctx.obj['verbose'] = verbose


# ==================== init Command ====================
# initコマンド（初期設定）

@cli.command()
@click.option(
    '--force', '-f',
    is_flag=True,
    help='既存の設定を上書き / Overwrite existing configuration'
)
@click.pass_context
def init(ctx, force: bool):
    """
    初期設定を実行（設定ディレクトリ・ファイル作成）
    Initialize configuration (create config directory and files)

    \b
    実行内容 / Actions:
        1. ~/.config/man-of-steel-soundtrack/ ディレクトリ作成
        2. config.json にデフォルト設定を書き込み
        3. phases.json に3フェーズを定義

    \b
    使用例 / Examples:
        soundtrack init           # 初回セットアップ
        soundtrack init --force   # 既存設定を上書き
    """
    logger = logging.getLogger(__name__)

    # 設定ディレクトリ作成 / Create config directory
    logger.info(f"Initializing Man of Steel Soundtrack...")
    logger.info(f"Creating config directory: {CONFIG_DIR}")

    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        logger.error(f"Failed to create config directory: {e}")
        logger.error(f"Check permissions for {CONFIG_DIR}")
        raise click.Abort()

    # 設定ファイル存在確認 / Check if config file exists
    if CONFIG_FILE.exists() and not force:
        logger.error(f"Config file already exists: {CONFIG_FILE}")
        logger.error(f"Use --force to overwrite")
        raise click.Abort()

    # デフォルト設定作成 / Create default configuration
    logger.info(f"Writing default config to {CONFIG_FILE.name}")
    default_config = UserConfig()

    if not save_config(default_config, CONFIG_FILE, with_comments=True):
        logger.error(f"Failed to save config file")
        raise click.Abort()

    # フェーズファイル作成 / Create phases file
    phases_file = CONFIG_DIR / "phases.json"
    logger.info(f"Writing default phases to {phases_file.name}")

    import json
    default_phases = [
        {
            "id": "phase-1",
            "description": "静かな導入部",
            "density": 0.15,
            "durationMultiplier": 1.0,
            "reverbTime": 8.0,
            "mix": 0.28,
            "volumeOffset": -1.0,
            "orchestraEnabled": False
        },
        {
            "id": "phase-2",
            "description": "緩やかな高揚",
            "density": 0.25,
            "durationMultiplier": 1.0,
            "reverbTime": 8.2,
            "mix": 0.3,
            "volumeOffset": 0.0,
            "orchestraEnabled": False
        },
        {
            "id": "phase-3",
            "description": "安定した持続",
            "density": 0.20,
            "durationMultiplier": 2.0,
            "reverbTime": 8.5,
            "mix": 0.32,
            "volumeOffset": 0.5,
            "orchestraEnabled": False
        }
    ]

    try:
        with open(phases_file, 'w', encoding='utf-8') as f:
            json.dump(default_phases, f, indent=2, ensure_ascii=False)
    except OSError as e:
        logger.error(f"Failed to create phases file: {e}")
        raise click.Abort()

    # 成功メッセージ / Success message
    click.secho("\n[SUCCESS] Initialization complete!", fg='green', bold=True)
    click.echo("\nNext steps:")
    click.echo(f"  1. Edit config: vim {CONFIG_FILE}")
    click.echo(f"  2. Start soundtrack: soundtrack start")
    click.echo(f"  3. Check status: soundtrack status")


# ==================== validate-config Command ====================
# validate-configコマンド（設定ファイル検証）

@cli.command(name='validate-config')
@click.argument(
    'config_file',
    type=click.Path(exists=True, path_type=Path),
    required=False,
    default=None,
)
@click.option(
    '--strict', '-s',
    is_flag=True,
    help='警告もエラーとして扱う / Treat warnings as errors'
)
@click.pass_context
def validate_config_cmd(ctx, config_file: Optional[Path], strict: bool):
    """
    設定ファイルをJSON Schemaで検証
    Validate configuration file against JSON Schema

    \b
    検証内容 / Validation checks:
        - JSON構文チェック
        - 必須フィールド存在確認
        - 値の型チェック
        - 範囲チェック（minimum/maximum）
        - 推奨範囲チェック（警告生成）

    \b
    使用例 / Examples:
        soundtrack validate-config                    # デフォルト設定検証
        soundtrack validate-config ~/my-config.json   # カスタム設定検証
        soundtrack validate-config --strict           # 警告もエラー扱い

    \b
    終了コード / Exit codes:
        0 - 有効（警告なし）
        2 - バリデーションエラーまたは警告（--strict時）
    """
    logger = logging.getLogger(__name__)

    # 設定ファイルパス決定 / Determine config file path
    if config_file is None:
        config_file = ctx.obj.get('config_path') or CONFIG_FILE

    logger.info(f"Validating config file: {config_file}")

    # 設定ファイル存在確認 / Check if config file exists
    if not config_file.exists():
        logger.error(f"Config file not found: {config_file}")
        raise click.Abort()

    # JSON読み込み / Load JSON
    import json
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON syntax: {e}")
        raise click.Abort()

    # バリデーション実行 / Run validation
    is_valid, errors, warnings = validate_config(config_data)

    # 結果表示 / Display results
    if is_valid and not warnings:
        click.secho("\n[SUCCESS] Config file is valid.", fg='green', bold=True)
        click.echo("\nNo errors or warnings found. Configuration is ready to use.")
        return

    # エラー表示 / Display errors
    if not is_valid:
        click.secho("\n[ERROR] Config file validation failed.", fg='red', bold=True)
        click.echo("\nErrors:")
        for error in errors:
            click.secho(f"  - {error}", fg='red')

    # 警告表示 / Display warnings
    if warnings:
        if not is_valid:
            click.echo("")  # 空行
        click.secho("\nWarnings:", fg='yellow', bold=True)
        for warning in warnings:
            click.secho(f"  - {warning}", fg='yellow')

    # 終了コード判定 / Determine exit code
    if not is_valid:
        raise click.Abort()
    elif strict and warnings:
        logger.error("Validation failed due to warnings (strict mode)")
        raise click.Abort()


# ==================== start Command ====================
# startコマンド（サウンドトラック起動）

@cli.command()
@click.option(
    '--daemon', '-d',
    is_flag=True,
    help='バックグラウンドで起動 / Run in background (daemon mode)'
)
@click.option(
    '--dry-run',
    is_flag=True,
    help='設定検証のみ（実際には起動しない） / Validate config only without starting'
)
@click.pass_context
def start(ctx, daemon: bool, dry_run: bool):
    """
    サウンドトラック生成を開始
    Start soundtrack generation

    \b
    動作フロー / Operation flow:
        1. 設定ファイル読み込み・検証
        2. SuperCollider起動（ポート57120）
        3. TidalCycles起動・接続
        4. オーディオパターン初期化
        5. ビルドフェーズスケジューラ起動
        6. PIDファイル作成

    \b
    使用例 / Examples:
        soundtrack start              # フォアグラウンドで起動
        soundtrack start --daemon     # バックグラウンドで起動
        soundtrack start --dry-run    # 設定検証のみ

    \b
    終了 / Stopping:
        Ctrl+C または soundtrack stop コマンド
    """
    import subprocess
    import signal
    import time
    from .utils import create_pid_file, read_pid_file
    from .scheduler import PhaseScheduler
    from .monitor import PerformanceMonitor
    logger = logging.getLogger(__name__)

    click.echo("🎵 Man of Steel Soundtrack - Starting...")

    if daemon:
        logger.warning("Daemon mode is not yet implemented; running in foreground.")
        click.secho("[INFO] Daemon flag ignored (foreground only)", fg='yellow')

    # 設定ロード / Load configuration
    config_path = ctx.obj.get('config_path')
    config = load_config(config_path)

    logger.info("Configuration loaded:")
    logger.info(f"  - Drum Probability: {config.drumProbability}%")
    logger.info(f"  - Reverb Time: {config.reverbTime} seconds")
    logger.info(f"  - Volume: {config.volume} dB")
    logger.info(f"  - Build Speed: {config.buildSpeed} minutes/phase")

    # Orchestra layer validation (P3 feature)
    if config.orchestraEnabled:
        logger.info(f"  - Orchestra: Enabled (MIDI Port: {config.orchestraMidiPort})")

        # MIDI port validation
        from .utils import validate_midi_port, get_midi_port_error_message

        if config.orchestraMidiPort:
            if not validate_midi_port(config.orchestraMidiPort):
                # MIDI port not found - warn but continue without orchestra
                logger.warning("⚠️  Orchestra layer MIDI port validation failed")
                logger.warning(get_midi_port_error_message(config.orchestraMidiPort))
                logger.warning("Proceeding without orchestra layer...")
                config.orchestraEnabled = False  # Disable orchestra for this session
        else:
            # No MIDI port specified
            logger.warning("⚠️  Orchestra enabled but no MIDI port specified in config")
            logger.warning("Set 'orchestraMidiPort' in config.json (e.g., 'IAC Driver Bus 1')")
            logger.warning("Proceeding without orchestra layer...")
            config.orchestraEnabled = False
    else:
        logger.info(f"  - Orchestra: Disabled (basic drums + reverb only)")

    if dry_run:
        click.secho("\n[DRY RUN] Configuration is valid. Not starting soundtrack.", fg='yellow')
        return

    # 既に起動中かチェック
    existing_pid = read_pid_file()
    if existing_pid and is_process_running(existing_pid):
        logger.error(f"Soundtrack is already running (PID: {existing_pid})")
        logger.error("Use 'soundtrack stop' first, or check 'soundtrack status'")
        raise click.Abort()

    # SuperCollider / TidalCycles ランタイムを起動
    runtime = SoundtrackRuntime(config=config, verbose=ctx.obj.get("verbose", False))
    try:
        runtime.start()
    except ProcessLaunchError as exc:
        logger.error(f"Failed to start audio runtime: {exc}")
        click.echo("\n[ERROR] Audio runtime failed to start. See logs for details.", err=True)
        runtime.stop()
        raise click.Abort()

    # PIDファイル作成
    if not create_pid_file():
        logger.error("Failed to create PID file")
        runtime.stop()
        raise click.Abort()

    click.secho("\n[SUCCESS] Audio runtime online!", fg='green', bold=True)

    click.secho("\n[SUCCESS] Soundtrack scheduler started!", fg='green', bold=True)
    logger.info("Phase scheduler and performance monitor active")
    logger.info("Press Ctrl+C to stop")

    # スケジューラ初期化
    scheduler = PhaseScheduler(config=config)
    scheduler.load_phases()
    scheduler.start()

    # モニター初期化
    monitor = PerformanceMonitor()

    # メインループ（Ctrl+Cまで継続）
    try:
        logger.info("Entering main loop...")
        while True:
            # フェーズ更新（1分ごと）
            scheduler.update()

            # パフォーマンス測定（1分ごと）
            metrics = monitor.measure()

            # 10分ごとにサマリー表示
            if int(time.time()) % 600 == 0:
                summary = monitor.get_summary()
                logger.info(f"Performance: CPU {summary['current']['cpu_percent']}%, Memory {summary['current']['memory_mb']} MB")

            # 60秒待機
            time.sleep(60)

    except KeyboardInterrupt:
        logger.info("\nReceived Ctrl+C, stopping gracefully...")
        click.echo("\n🛑 Stopping soundtrack...")

    finally:
        # クリーンアップ
        from .utils import delete_pid_file
        delete_pid_file()
        runtime.stop()
        click.secho("[SUCCESS] Soundtrack stopped", fg='green')
        logger.info("Cleanup complete")


# ==================== stop Command ====================
# stopコマンド（サウンドトラック停止）

@cli.command()
@click.option(
    '--force', '-f',
    is_flag=True,
    help='強制終了（SIGKILL） / Force kill (SIGKILL)'
)
@click.pass_context
def stop(ctx, force: bool):
    """
    実行中のサウンドトラックを停止
    Stop running soundtrack

    \b
    動作フロー / Operation flow:
        1. PIDファイル読み込み
        2. プロセス存在確認
        3. 終了シグナル送信（SIGTERM / SIGKILL）
        4. プロセス終了待機
        5. PIDファイル削除

    \b
    使用例 / Examples:
        soundtrack stop          # 正常停止（SIGTERM）
        soundtrack stop --force  # 強制停止（SIGKILL）
    """
    import signal
    import time
    from .utils import read_pid_file, delete_pid_file

    logger = logging.getLogger(__name__)

    click.echo("🛑 Stopping soundtrack...")

    # PIDファイル読み込み
    pid = read_pid_file()

    if pid is None:
        # CLIプロセス PID が無い場合でも、runtime_state.json が存在する可能性がある
        runtime_state = read_runtime_state()
        if runtime_state:
            logger.warning("Soundtrack main PID not found, but runtime state exists. Attempting direct shutdown.")
            _stop_runtime_processes(runtime_state, force=force)
            return

        logger.error("Soundtrack is not running (no PID file found)")
        logger.info("If you believe this is an error, manually delete:")
        logger.info(f"  rm ~/.config/man-of-steel-soundtrack/soundtrack.pid")
        return

    # プロセス存在確認
    if not is_process_running(pid):
        logger.warning(f"Process {pid} is not running. Cleaning up PID file...")
        delete_pid_file()
        click.secho("[SUCCESS] PID file cleaned up", fg='yellow')
        return

    # 終了シグナル送信
    try:
        if force:
            logger.warning(f"Force killing process {pid} with SIGKILL...")
            import os
            os.kill(pid, signal.SIGKILL)
            click.secho("[SUCCESS] Process force killed", fg='yellow', bold=True)
        else:
            logger.info(f"Sending SIGTERM to process {pid}...")
            import os
            os.kill(pid, signal.SIGTERM)

            # グレースフルシャットダウン待機（最大10秒）
            logger.info("Waiting for graceful shutdown...")
            for i in range(10):
                time.sleep(1)
                if not is_process_running(pid):
                    break
                if i == 9:
                    logger.warning("Process did not stop gracefully. Use --force to kill.")
                    return

            click.secho("[SUCCESS] Soundtrack stopped gracefully", fg='green', bold=True)

    except ProcessLookupError:
        logger.warning("Process already terminated")
    except PermissionError:
        logger.error(f"Permission denied to kill process {pid}")
        logger.error("Try running with sudo or check process ownership")
        raise click.Abort()
    except Exception as e:
        logger.error(f"Failed to stop process: {e}")
        raise click.Abort()

    # PIDファイル削除
    delete_pid_file()
    runtime_state = read_runtime_state()
    if runtime_state:
        _stop_runtime_processes(runtime_state, force=force)
    logger.info("Cleanup complete")


# ==================== status Command ====================
# statusコマンド（ステータス表示）

@cli.command()
@click.option(
    '--format', '-f',
    type=click.Choice(['human', 'json'], case_sensitive=False),
    default='human',
    help='出力フォーマット / Output format'
)
@click.option(
    '--watch', '-w',
    is_flag=True,
    help='10秒ごとに更新（Ctrl+Cで終了） / Update every 10 seconds (Ctrl+C to stop)'
)
@click.pass_context
def status(ctx, format: str, watch: bool):
    """
    サウンドトラックの動作状態を表示
    Display soundtrack status

    \b
    表示内容 / Display information:
        - 動作状態（起動中/停止中）
        - プロセスID
        - 稼働時間
        - 現在のビルドフェーズ
        - CPU/メモリ使用率
        - オーディオドロップアウト回数

    \b
    使用例 / Examples:
        soundtrack status                  # 人間可読形式
        soundtrack status --format json    # JSON形式（スクリプト用）
        soundtrack status --watch          # リアルタイム監視
    """
    import json as json_module
    import time
    from datetime import datetime
    from .utils import read_pid_file, is_process_running, get_process_info, format_uptime

    logger = logging.getLogger(__name__)

    def display_status():
        """ステータス情報を取得・表示"""
        # PIDファイル読み込み
        pid = read_pid_file()

        if pid is None or not is_process_running(pid):
            # 停止中
            status_data = {
                "status": "stopped",
                "message": "Soundtrack is not running"
            }
            runtime_state = read_runtime_state()
            if runtime_state:
                status_data["runtime"] = _format_runtime_state(runtime_state)

            if format == 'json':
                click.echo(json_module.dumps(status_data, indent=2))
            else:
                click.secho("\n📊 Soundtrack Status", bold=True)
                click.secho("=" * 60)
                click.secho("Status:      ", nl=False)
                click.secho("Stopped", fg='yellow', bold=True)
                click.echo("\nUse 'soundtrack start' to begin playback")
            return

        # プロセス情報取得
        process_info = get_process_info(pid)

        if process_info is None:
            click.secho("[ERROR] Failed to get process information", fg='red')
            return

        # 稼働時間計算
        uptime_seconds = time.time() - process_info['create_time']
        uptime_str = format_uptime(uptime_seconds)

        runtime_state = read_runtime_state()

        # ステータスデータ構築
        status_data = {
            "status": "running",
            "pid": pid,
            "uptime_seconds": int(uptime_seconds),
            "uptime_human": uptime_str,
            "performance": {
                "cpu_percent": round(process_info['cpu_percent'], 1),
                "memory_mb": round(process_info['memory_mb'], 0)
            },
            "runtime": _format_runtime_state(runtime_state) if runtime_state else None
        }

        # 表示
        if format == 'json':
            click.echo(json_module.dumps(status_data, indent=2))
        else:
            # 人間可読形式
            click.secho("\n📊 Soundtrack Status", bold=True)
            click.secho("=" * 60)
            click.secho("Status:      ", nl=False)
            click.secho("Running", fg='green', bold=True)
            click.echo(f"PID:         {pid}")
            click.echo(f"Uptime:      {uptime_str}")
            click.echo("")
            click.secho("Performance:", bold=True)
            click.echo(f"  CPU Usage:         {status_data['performance']['cpu_percent']}%")
            click.echo(f"  Memory Usage:      {status_data['performance']['memory_mb']:.0f} MB")
            click.echo("")
            if runtime_state:
                click.secho("Runtime Processes:", bold=True)
                runtime_info = status_data["runtime"]
                for label in ("supercollider", "tidal"):
                    proc_info = runtime_info.get(label)
                    click.echo(
                        f"  {label.title():<14}: "
                        f"{'Running' if proc_info['running'] else 'Stopped'}"
                        f" (PID: {proc_info['pid'] or 'n/a'})"
                    )
                warnings = runtime_info.get("warnings", {})
                if warnings and (warnings.get("supercollider") or warnings.get("tidal")):
                    click.echo("")
                    click.secho("Warnings:", fg='yellow', bold=True)
                    for label in ("supercollider", "tidal"):
                        for warning in warnings.get(label, []):
                            click.echo(f"  - ({label}) {warning}")
            click.echo("")
            click.echo("Note: Phase information requires scheduler integration")
            click.secho("=" * 60)

    # 1回表示
    display_status()

    # Watchモード
    if watch:
        try:
            click.echo("\n[Watching... Press Ctrl+C to stop]")
            while True:
                time.sleep(10)
                # 画面クリア（ANSI escape）
                click.echo("\033[2J\033[H", nl=False)
                display_status()
        except KeyboardInterrupt:
            click.echo("\n[Watch stopped]")


# ==================== Helper Functions ====================

def _stop_runtime_processes(state: dict, force: bool) -> None:
    """
    runtime_state.json に記録された子プロセス PID を停止する。
    """
    logger = logging.getLogger(__name__)

    for label, key in (("SuperCollider", "supercollider_pid"), ("TidalCycles", "tidal_pid")):
        pid = state.get(key)
        if not pid:
            continue

        if not is_process_running(pid):
            logger.debug(f"{label} process {pid} already stopped.")
            continue

        sig = signal.SIGKILL if force else signal.SIGTERM
        logger.info(f"Stopping {label} process {pid} with {'SIGKILL' if force else 'SIGTERM'}")
        try:
            os.kill(pid, sig)
            # give it a moment to exit
            for _ in range(10):
                if not is_process_running(pid):
                    break
                time.sleep(0.5)
            else:
                logger.warning(f"{label} process {pid} did not terminate; escalating to SIGKILL")
                os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            logger.debug(f"{label} process {pid} no longer exists.")
        except PermissionError:
            logger.error(f"No permission to stop {label} process {pid}.")
        except Exception as exc:
            logger.error(f"Failed to stop {label} process {pid}: {exc}")


def _format_runtime_state(state: Optional[dict]) -> Optional[dict]:
    """
    runtime_state.json の内容を表示用に整形する。
    """
    if not state:
        return None

    formatted = {
        "supercollider": {
            "pid": state.get("supercollider_pid"),
            "running": is_process_running(state.get("supercollider_pid", -1)),
        },
        "tidal": {
            "pid": state.get("tidal_pid"),
            "running": is_process_running(state.get("tidal_pid", -1)),
        },
        "warnings": state.get("warnings", {}),
        "timestamp": state.get("timestamp"),
    }
    return formatted


# ==================== Entry Point ====================
# エントリポイント

if __name__ == '__main__':
    cli()
