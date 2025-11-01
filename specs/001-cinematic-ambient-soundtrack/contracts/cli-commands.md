# CLI Commands Contract: Man of Steel Soundtrack

**Version**: 1.0.0
**Date**: 2025-10-31
**Feature**: 001-cinematic-ambient-soundtrack

## 概要

このドキュメントは、`soundtrack` CLIコマンドの完全な仕様を定義します。すべてのコマンドは`click`ライブラリ（Python）で実装され、TidalCycles/SuperColliderを制御します。

---

## Base Command: `soundtrack`

### Synopsis
```bash
soundtrack [OPTIONS] COMMAND [ARGS]...
```

### Global Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--version` | `-v` | flag | - | バージョン情報を表示して終了 |
| `--help` | `-h` | flag | - | ヘルプメッセージを表示して終了 |
| `--verbose` | | flag | false | 詳細なログ出力を有効化 |
| `--config` | `-c` | path | `~/.config/man-of-steel-soundtrack/config.json` | 設定ファイルのパス |

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | 成功 |
| 1 | 一般的なエラー（設定ファイル読み込み失敗等） |
| 2 | バリデーションエラー（無効なパラメータ） |
| 3 | システムエラー（SuperCollider起動失敗等） |
| 4 | ユーザー中断（Ctrl+C） |

---

## Command: `start`

### 説明
音源生成を開始します。TidalCycles/SuperColliderを起動し、2時間の連続再生を開始します。

### Synopsis
```bash
soundtrack start [OPTIONS]
```

### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--config` | `-c` | path | `~/.config/man-of-steel-soundtrack/config.json` | 設定ファイルのパス |
| `--daemon` | `-d` | flag | false | バックグラウンドで起動（launchdを使用） |
| `--dry-run` | | flag | false | 設定を検証するのみで実際には起動しない |

### Examples

```bash
# デフォルト設定で起動
soundtrack start

# カスタム設定ファイルで起動
soundtrack start --config ~/my-config.json

# バックグラウンドで起動
soundtrack start --daemon

# 設定検証のみ
soundtrack start --dry-run
```

### Behavior

1. **設定ファイル読み込み**: `--config`で指定されたJSONを読み込み
2. **バリデーション**: JSON Schemaで検証、無効な値はデフォルト値にフォールバック
3. **SuperCollider起動**: `sclang`プロセスを起動（ポート57120）
4. **TidalCycles起動**: `ghci`でTidalCyclesを起動、SuperColliderに接続
5. **パターン開始**: 初期BuildPhaseに基づいてAudioPatternを生成
6. **スケジューラ起動**: Pythonの`schedule`で20-40分ごとにBuildPhase切り替え
7. **PIDファイル作成**: `~/.config/man-of-steel-soundtrack/soundtrack.pid`に保存

### Output

```
[INFO] Loading config from /Users/user/.config/man-of-steel-soundtrack/config.json
[INFO] Config validation passed
[INFO] Starting SuperCollider... OK (PID: 12345)
[INFO] Starting TidalCycles... OK
[INFO] Initializing audio patterns... OK
[INFO] Starting build phase scheduler... OK
[SUCCESS] Soundtrack is now playing. Press Ctrl+C to stop, or use 'soundtrack stop'.
```

### Error Handling

| Error | Exit Code | Message |
|-------|-----------|---------|
| Config file not found | 1 | `ERROR: Config file not found at <path>. Using defaults.` |
| Invalid JSON | 1 | `ERROR: Invalid JSON in config file. Check syntax.` |
| SuperCollider not installed | 3 | `ERROR: SuperCollider not found. Install from https://supercollider.github.io/` |
| TidalCycles not installed | 3 | `ERROR: TidalCycles not found. Run 'cabal install tidal'` |
| Already running | 1 | `ERROR: Soundtrack is already running (PID: <pid>). Use 'soundtrack stop' first.` |

---

## Command: `stop`

### 説明
実行中の音源生成を停止します。TidalCycles/SuperColliderを正常終了させます。

### Synopsis
```bash
soundtrack stop [OPTIONS]
```

### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--force` | `-f` | flag | false | 強制終了（SIGKILL）。通常は使用しない |

### Examples

```bash
# 正常停止
soundtrack stop

# 強制停止（プロセスが応答しない場合）
soundtrack stop --force
```

### Behavior

1. **PIDファイル確認**: `~/.config/man-of-steel-soundtrack/soundtrack.pid`を読み込み
2. **プロセス確認**: PIDが有効かチェック
3. **終了シグナル送信**: SIGTERMを送信（`--force`の場合はSIGKILL）
4. **クリーンアップ**: PIDファイルを削除

### Output

```
[INFO] Stopping soundtrack (PID: 12345)...
[INFO] Waiting for graceful shutdown...
[SUCCESS] Soundtrack stopped successfully.
```

### Error Handling

| Error | Exit Code | Message |
|-------|-----------|---------|
| PID file not found | 1 | `ERROR: Soundtrack is not running.` |
| Invalid PID | 1 | `ERROR: PID file contains invalid data.` |
| Process not found | 1 | `WARNING: Process not found. Cleaning up PID file.` |

---

## Command: `status`

### 説明
現在の動作状態を表示します。CPU/メモリ使用率、現在のBuildPhase、再生時間等を出力します。

### Synopsis
```bash
soundtrack status [OPTIONS]
```

### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--format` | `-f` | choice | `human` | 出力フォーマット: `human`, `json` |
| `--watch` | `-w` | flag | false | 10秒ごとに更新し続ける（Ctrl+Cで終了） |

### Examples

```bash
# 人間可読形式で表示
soundtrack status

# JSON形式で表示（スクリプト用）
soundtrack status --format json

# リアルタイム監視
soundtrack status --watch
```

### Output (human format)

```
Soundtrack Status
=================
Status:      Running
PID:         12345
Uptime:      45 minutes
Current Phase: Phase 2 - "緩やかな高揚" (30-60 min)
Next Phase:  Phase 3 - "安定した持続" (in 15 minutes)

Audio Configuration:
  Drum Probability:  20%
  Reverb Time:       8.0 seconds
  Volume:            -14 dB
  Build Speed:       30 minutes/phase
  Orchestra:         Disabled

Performance:
  CPU Usage:         12.3%
  Memory Usage:      387 MB
  Audio Dropouts:    0 (in last 10 min)
```

### Output (JSON format)

```json
{
  "status": "running",
  "pid": 12345,
  "uptime_seconds": 2700,
  "current_phase": {
    "id": "phase-2",
    "description": "緩やかな高揚",
    "start_time": 1800,
    "end_time": 3600,
    "density": 0.25
  },
  "next_phase": {
    "id": "phase-3",
    "description": "安定した持続",
    "time_until_start": 900
  },
  "config": {
    "drumProbability": 20,
    "reverbTime": 8.0,
    "volume": -14,
    "buildSpeed": 30,
    "orchestraEnabled": false
  },
  "performance": {
    "cpu_percent": 12.3,
    "memory_mb": 387,
    "audio_dropouts": 0
  }
}
```

### Error Handling

| Error | Exit Code | Message |
|-------|-----------|---------|
| Not running | 1 | `Soundtrack is not running.` (human) / `{"status": "stopped"}` (JSON) |

---

## Command: `validate-config`

### 説明
設定ファイルをJSON Schemaで検証し、問題があれば詳細を表示します。

### Synopsis
```bash
soundtrack validate-config [OPTIONS] [CONFIG_FILE]
```

### Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `CONFIG_FILE` | path | `~/.config/man-of-steel-soundtrack/config.json` | 検証する設定ファイル |

### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--strict` | `-s` | flag | false | 警告もエラーとして扱う |

### Examples

```bash
# デフォルト設定を検証
soundtrack validate-config

# カスタム設定を検証
soundtrack validate-config ~/my-config.json

# 厳格モード（警告もエラー）
soundtrack validate-config --strict
```

### Output (成功)

```
[SUCCESS] Config file is valid.

Warnings:
  - drumProbability (30%) is higher than recommended (10-30%). May disturb concentration.
  - reverbTime (5.0 sec) is lower than recommended (6-10 sec). Spatial effect may be reduced.
```

### Output (失敗)

```
[ERROR] Config file validation failed.

Errors:
  - drumProbability: 150 is not in range [0, 100]
  - reverbTime: "eight" is not a number

Warnings:
  - volume (-5 dB) is higher than recommended (-18 to -10 dB). May cause hearing fatigue.
```

### Exit Codes

| Condition | Exit Code |
|-----------|-----------|
| Valid (no warnings) | 0 |
| Valid (with warnings) | 0 (or 2 with `--strict`) |
| Invalid | 2 |

---

## Command: `init`

### 説明
初回セットアップを実行します。設定ファイルとディレクトリを作成し、デフォルト値を設定します。

### Synopsis
```bash
soundtrack init [OPTIONS]
```

### Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--force` | `-f` | flag | false | 既存の設定を上書き |

### Examples

```bash
# 初回セットアップ
soundtrack init

# 既存設定を上書き
soundtrack init --force
```

### Behavior

1. **ディレクトリ作成**: `~/.config/man-of-steel-soundtrack/`
2. **デフォルト設定ファイル作成**: `config.json`にデフォルト値を書き込み
3. **フェーズファイル作成**: `phases.json`に3フェーズを定義

### Output

```
[INFO] Initializing Man of Steel Soundtrack...
[INFO] Creating config directory: /Users/user/.config/man-of-steel-soundtrack/
[INFO] Writing default config to config.json
[INFO] Writing default phases to phases.json
[SUCCESS] Initialization complete!

Next steps:
  1. Edit config: vim ~/.config/man-of-steel-soundtrack/config.json
  2. Start soundtrack: soundtrack start
  3. Check status: soundtrack status
```

### Error Handling

| Error | Exit Code | Message |
|-------|-----------|---------|
| Config already exists (no `--force`) | 1 | `ERROR: Config already exists. Use --force to overwrite.` |
| Permission denied | 1 | `ERROR: Cannot create config directory. Check permissions.` |

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `SOUNDTRACK_CONFIG` | `~/.config/man-of-steel-soundtrack/config.json` | 設定ファイルのデフォルトパス |
| `SOUNDTRACK_LOG_LEVEL` | `INFO` | ログレベル: `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `SC_PORT` | `57120` | SuperColliderのOSCポート |

---

## Logging

すべてのログは標準出力（INFO以上）と標準エラー出力（ERROR）に出力されます。

### Log Format

```
[LEVEL] <timestamp> <message>
```

### Example

```
[INFO] 2025-10-31T13:45:12 Loading config from /Users/user/.config/man-of-steel-soundtrack/config.json
[WARNING] 2025-10-31T13:45:13 drumProbability (30%) is higher than recommended
[ERROR] 2025-10-31T13:45:20 Failed to connect to SuperCollider at 127.0.0.1:57120
```

---

## Future Extensions (Out of Scope for V1)

以下の機能は将来のバージョンで検討されます：

- `soundtrack export <output.wav>`: 2時間の音源をWAVファイルにエクスポート
- `soundtrack preset <name>`: プリセット設定の保存・呼び出し
- `soundtrack visualize`: リアルタイムの波形/スペクトラム表示

---

## Testing Contract

### Unit Tests (pytest)

```python
def test_validate_config_valid():
    """有効な設定ファイルのバリデーション"""
    result = validate_config({"drumProbability": 20, ...})
    assert result.is_valid == True

def test_validate_config_out_of_range():
    """範囲外の値でバリデーション失敗"""
    result = validate_config({"drumProbability": 150, ...})
    assert result.is_valid == False
    assert "not in range" in result.errors[0]

def test_start_command_already_running():
    """既に起動中の場合はエラー"""
    with patch('os.path.exists', return_value=True):
        result = start_command()
        assert result.exit_code == 1
```

### Integration Tests

```bash
# 起動→ステータス確認→停止のフルフロー
soundtrack init --force
soundtrack start --daemon
sleep 5
soundtrack status --format json | jq '.status' | grep "running"
soundtrack stop
```

---

**Next**: JSON Schema詳細（config-schema.json）
