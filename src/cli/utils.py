"""
Utility Functions - ユーティリティ関数
ログ管理、PIDファイル管理、プロセス監視などの共通機能

このモジュールは、CLIアプリケーション全体で使用される補助機能を提供します：
- 構造化ログ出力（標準出力/標準エラー出力）
- PIDファイル管理（soundtrack起動/停止の追跡）
- プロセス存在確認
"""

import logging
import sys
import os
from pathlib import Path
from typing import Optional
import psutil


# 設定ディレクトリパス / Configuration directory path
CONFIG_DIR = Path.home() / ".config" / "man-of-steel-soundtrack"
PID_FILE = CONFIG_DIR / "soundtrack.pid"


# ==================== Logging Utilities ====================
# ログユーティリティ

class ColoredFormatter(logging.Formatter):
    """
    カラー付きログフォーマッター（ターミナル出力用）
    Colored log formatter for terminal output

    ログレベルごとに色を変えて、視認性を向上させます：
    - INFO: 緑色 - 通常の動作情報
    - WARNING: 黄色 - 注意が必要な状況（設定の推奨範囲外等）
    - ERROR: 赤色 - エラー発生（起動失敗、設定エラー等）
    - DEBUG: グレー - 開発用詳細情報
    """

    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[90m',      # グレー / Gray
        'INFO': '\033[92m',       # 緑色 / Green
        'WARNING': '\033[93m',    # 黄色 / Yellow
        'ERROR': '\033[91m',      # 赤色 / Red
        'RESET': '\033[0m',       # リセット / Reset
    }

    def format(self, record):
        """
        ログレコードをフォーマット（色付き）
        Format log record with colors

        Format: [LEVEL] timestamp message
        Example: [INFO] 2025-10-31T14:30:00 Config loaded successfully
        """
        color = self.COLORS.get(record.levelname, self.COLORS['RESET'])
        reset = self.COLORS['RESET']

        # Format: [LEVEL] message
        record.levelname = f"{color}[{record.levelname}]{reset}"
        return super().format(record)


def setup_logging(verbose: bool = False) -> None:
    """
    ログシステムのセットアップ
    Setup logging system for CLI application

    ログ設定：
    - 標準出力: INFO以上のメッセージ
    - 標準エラー出力: ERROR以上のメッセージ
    - verbose=True時: DEBUG以上のメッセージ（開発・トラブルシューティング用）

    Args:
        verbose: True=詳細ログ有効化（DEBUG含む）

    Examples:
        >>> setup_logging(verbose=False)  # 通常モード: INFO以上
        >>> setup_logging(verbose=True)   # 詳細モード: DEBUG以上
    """
    # ログレベル決定 / Determine log level
    level = logging.DEBUG if verbose else logging.INFO

    # ルートロガー設定 / Configure root logger
    logger = logging.getLogger()
    logger.setLevel(level)

    # 既存のハンドラをクリア / Clear existing handlers
    logger.handlers.clear()

    # 標準出力ハンドラ（INFO以上） / stdout handler (INFO+)
    stdout_handler = logging.StreamHandler(sys.stdout)
    stdout_handler.setLevel(level)
    stdout_handler.addFilter(lambda record: record.levelno < logging.ERROR)
    stdout_formatter = ColoredFormatter('[%(levelname)s] %(message)s')
    stdout_handler.setFormatter(stdout_formatter)
    logger.addHandler(stdout_handler)

    # 標準エラー出力ハンドラ（ERROR以上） / stderr handler (ERROR+)
    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setLevel(logging.ERROR)
    stderr_formatter = ColoredFormatter('[%(levelname)s] %(message)s')
    stderr_handler.setFormatter(stderr_formatter)
    logger.addHandler(stderr_handler)


# ==================== PID File Management ====================
# PIDファイル管理

def create_pid_file(pid: Optional[int] = None) -> bool:
    """
    PIDファイルを作成し、プロセスIDを記録
    Create PID file and record process ID

    soundtrack起動時に呼び出され、プロセスIDを~/.config/man-of-steel-soundtrack/soundtrack.pid
    に保存します。これにより、`soundtrack stop`や`soundtrack status`が動作中のプロセスを
    特定できるようになります。

    Args:
        pid: プロセスID（省略時は現在のプロセスID使用）

    Returns:
        bool: 作成成功時True、失敗時False

    Raises:
        OSError: ディレクトリ作成やファイル書き込みに失敗した場合

    Examples:
        >>> create_pid_file()  # 現在のプロセスIDを記録
        True
        >>> create_pid_file(12345)  # 指定されたPIDを記録
        True
    """
    logger = logging.getLogger(__name__)

    # PID決定 / Determine PID
    if pid is None:
        pid = os.getpid()

    # ディレクトリ作成 / Create directory
    try:
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        logger.error(f"Failed to create config directory: {e}")
        return False

    # PIDファイル書き込み / Write PID file
    try:
        with open(PID_FILE, 'w') as f:
            f.write(str(pid))
        logger.debug(f"PID file created: {PID_FILE} (PID: {pid})")
        return True
    except OSError as e:
        logger.error(f"Failed to create PID file: {e}")
        return False


def read_pid_file() -> Optional[int]:
    """
    PIDファイルからプロセスIDを読み込む
    Read process ID from PID file

    Returns:
        Optional[int]: プロセスID（ファイルが存在しない/無効な場合はNone）

    Examples:
        >>> pid = read_pid_file()
        >>> if pid:
        ...     print(f"Soundtrack is running with PID: {pid}")
        ... else:
        ...     print("Soundtrack is not running")
    """
    logger = logging.getLogger(__name__)

    # PIDファイル存在確認 / Check PID file existence
    if not PID_FILE.exists():
        logger.debug("PID file not found")
        return None

    # PIDファイル読み込み / Read PID file
    try:
        with open(PID_FILE, 'r') as f:
            pid_str = f.read().strip()
            pid = int(pid_str)
        logger.debug(f"Read PID from file: {pid}")
        return pid
    except (ValueError, OSError) as e:
        logger.error(f"Failed to read PID file: {e}")
        return None


def delete_pid_file() -> bool:
    """
    PIDファイルを削除
    Delete PID file

    soundtrack停止時に呼び出され、プロセス追跡情報をクリーンアップします。

    Returns:
        bool: 削除成功時True、失敗時False

    Examples:
        >>> delete_pid_file()
        True
    """
    logger = logging.getLogger(__name__)

    # PIDファイル存在確認 / Check PID file existence
    if not PID_FILE.exists():
        logger.debug("PID file does not exist, nothing to delete")
        return True

    # PIDファイル削除 / Delete PID file
    try:
        PID_FILE.unlink()
        logger.debug(f"PID file deleted: {PID_FILE}")
        return True
    except OSError as e:
        logger.error(f"Failed to delete PID file: {e}")
        return False


def is_process_running(pid: int) -> bool:
    """
    指定されたプロセスIDが実行中かチェック
    Check if process with given PID is running

    Args:
        pid: チェックするプロセスID

    Returns:
        bool: プロセスが実行中ならTrue、それ以外はFalse

    Examples:
        >>> pid = read_pid_file()
        >>> if pid and is_process_running(pid):
        ...     print("Soundtrack is running")
        ... else:
        ...     print("Soundtrack is not running")
    """
    try:
        # psutilでプロセス存在確認 / Check process existence with psutil
        process = psutil.Process(pid)
        return process.is_running()
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return False


def get_process_info(pid: int) -> Optional[dict]:
    """
    プロセス情報を取得（CPU使用率、メモリ使用量等）
    Get process information (CPU usage, memory usage, etc.)

    Args:
        pid: 情報を取得するプロセスID

    Returns:
        Optional[dict]: プロセス情報の辞書（取得失敗時はNone）
            - pid: プロセスID
            - name: プロセス名
            - cpu_percent: CPU使用率（%）
            - memory_mb: メモリ使用量（MB）
            - create_time: プロセス作成時刻（Unix timestamp）

    Examples:
        >>> info = get_process_info(12345)
        >>> if info:
        ...     print(f"CPU: {info['cpu_percent']}%")
        ...     print(f"Memory: {info['memory_mb']} MB")
    """
    logger = logging.getLogger(__name__)

    try:
        process = psutil.Process(pid)

        # プロセス情報収集 / Collect process information
        # Note: cpu_percent()は初回呼び出し時は0を返すため、interval指定
        cpu_percent = process.cpu_percent(interval=0.1)
        memory_info = process.memory_info()
        memory_mb = memory_info.rss / (1024 * 1024)  # bytes to MB

        return {
            "pid": pid,
            "name": process.name(),
            "cpu_percent": cpu_percent,
            "memory_mb": memory_mb,
            "create_time": process.create_time(),
        }
    except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
        logger.error(f"Failed to get process info: {e}")
        return None


def format_uptime(seconds: float) -> str:
    """
    秒数を人間が読みやすい形式にフォーマット
    Format seconds to human-readable uptime string

    Args:
        seconds: 秒数

    Returns:
        str: フォーマットされた時間文字列

    Examples:
        >>> format_uptime(125)
        '2 minutes'
        >>> format_uptime(3665)
        '1 hour 1 minute'
        >>> format_uptime(7320)
        '2 hours 2 minutes'
    """
    if seconds < 60:
        return f"{int(seconds)} seconds"

    minutes = int(seconds // 60)
    hours = int(minutes // 60)
    remaining_minutes = minutes % 60

    if hours == 0:
        return f"{minutes} minutes"
    elif remaining_minutes == 0:
        return f"{hours} hour{'s' if hours > 1 else ''}"
    else:
        return f"{hours} hour{'s' if hours > 1 else ''} {remaining_minutes} minute{'s' if remaining_minutes > 1 else ''}"


# ==================== MIDI Port Utilities ====================
# MIDIポートユーティリティ（P3 Orchestra Layer機能）

def enumerate_midi_ports() -> list:
    """
    利用可能なMIDI出力ポートを列挙
    Enumerate available MIDI output ports

    オーケストラレイヤー（P3機能）では、外部MIDI音源（VST/AU）に
    弦・金管のサステインパターンを送信するため、MIDIポートが必要です。

    macOS環境では、以下のポートが利用可能：
    - IAC Driver Bus 1: 仮想MIDIポート（標準搭載、AudioMIDI設定で有効化）
    - External MIDI 1-N: 物理MIDI機器接続時
    - 各種DAW仮想ポート: Logic, Ableton等のアプリケーションポート

    Returns:
        list: MIDI出力ポート名のリスト

    Examples:
        >>> ports = enumerate_midi_ports()
        >>> print(ports)
        ['IAC Driver Bus 1', 'External MIDI 1']

    風景的イメージ:
        MIDIポートは「オーケストラへの電話回線」
        正しいポートを選ばないと、演奏家に指示が届きません
    """
    try:
        import rtmidi
        midi_out = rtmidi.MidiOut()
        port_count = midi_out.get_port_count()

        ports = []
        for i in range(port_count):
            port_name = midi_out.get_port_name(i)
            ports.append(port_name)

        return ports

    except ImportError:
        logger = logging.getLogger(__name__)
        logger.warning("python-rtmidi not installed. Orchestra layer requires 'pip install python-rtmidi'")
        return []
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Failed to enumerate MIDI ports: {e}")
        return []


def validate_midi_port(port_name: str) -> bool:
    """
    指定されたMIDIポートが存在するか確認
    Validate if specified MIDI port exists

    Args:
        port_name: 確認するMIDIポート名（例: "IAC Driver Bus 1"）

    Returns:
        bool: ポートが存在すればTrue、存在しなければFalse

    Examples:
        >>> validate_midi_port("IAC Driver Bus 1")
        True
        >>> validate_midi_port("NonExistent Port")
        False

    風景的イメージ:
        「オーケストラへの電話番号が正しいか確認する」
    """
    if not port_name:
        return False

    available_ports = enumerate_midi_ports()
    return port_name in available_ports


def get_midi_port_error_message(port_name: str) -> str:
    """
    MIDIポートエラー時の詳細メッセージを生成
    Generate detailed error message for MIDI port not found

    Args:
        port_name: 見つからなかったMIDIポート名

    Returns:
        str: ユーザーフレンドリーなエラーメッセージ

    Examples:
        >>> msg = get_midi_port_error_message("Invalid Port")
        >>> print(msg)
        MIDI port 'Invalid Port' not found.

        Available ports:
          - IAC Driver Bus 1
          - External MIDI 1
        ...

    風景的イメージ:
        「電話番号が間違っていますよ、正しい番号はこちらです」という案内
    """
    available_ports = enumerate_midi_ports()

    error_msg = f"MIDI port '{port_name}' not found.\n\n"

    if available_ports:
        error_msg += "Available MIDI ports:\n"
        for port in available_ports:
            error_msg += f"  - {port}\n"
        error_msg += "\n"
        error_msg += "Update config.json with one of the above ports:\n"
        error_msg += '  "orchestraMidiPort": "IAC Driver Bus 1"\n'
    else:
        error_msg += "No MIDI ports found on this system.\n\n"
        error_msg += "To use orchestra layer (P3 feature), you need:\n"
        error_msg += "1. Install python-rtmidi: pip install python-rtmidi\n"
        error_msg += "2. Enable IAC Driver in macOS Audio MIDI Setup:\n"
        error_msg += "   - Open /Applications/Utilities/Audio MIDI Setup.app\n"
        error_msg += "   - Window → Show MIDI Studio\n"
        error_msg += "   - Double-click 'IAC Driver'\n"
        error_msg += "   - Check 'Device is online'\n"
        error_msg += "   - Add a bus named 'Bus 1'\n"

    return error_msg
