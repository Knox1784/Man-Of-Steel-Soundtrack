# Data Model: Man of Steel風シネマティック・アンビエント音源システム

**Date**: 2025-10-31
**Feature**: 001-cinematic-ambient-soundtrack
**Phase**: 1 (Design & Contracts)

## 概要

このシステムは4つの主要エンティティで構成されます：
1. **UserConfig**: ユーザーが調整可能なパラメータ
2. **AudioPattern**: TidalCyclesで生成されるリズム・音色パターン
3. **ReverbProfile**: SuperColliderの残響設定
4. **BuildPhase**: 時間経過に伴う音楽的セクション

---

## Entity: UserConfig

### 説明
ユーザーがJSON設定ファイルで調整可能なパラメータを保持するエンティティ。システム起動時に読み込まれ、すべての音響生成に影響します。

### フィールド

| フィールド名 | 型 | 必須 | 範囲/制約 | デフォルト値 | 説明 |
|-------------|-----|------|---------|------------|------|
| `drumProbability` | number | Yes | 0〜100 | 20 | 低域ドラムの発生確率（%）。20% = 約5秒に1回のドラム |
| `reverbTime` | number | Yes | 2〜15 | 8 | 残響の減衰時間T60（秒）。8秒 = 大聖堂のような壮大な空間感 |
| `volume` | number | Yes | -60〜0 | -14 | 全体音量（dB）。-14dB = 作業BGMに適した音量 |
| `buildSpeed` | number | Yes | 10〜60 | 30 | パターン密度の変化速度（分）。30分 = 緩やかなビルドアップ |
| `orchestraEnabled` | boolean | No | true/false | false | オーケストラレイヤーの有効/無効（P3オプション機能） |

### バリデーションルール

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "properties": {
    "drumProbability": {
      "type": "number",
      "minimum": 0,
      "maximum": 100,
      "description": "ドラム発生確率（%）。推奨: 10-30"
    },
    "reverbTime": {
      "type": "number",
      "minimum": 2,
      "maximum": 15,
      "description": "残響減衰時間T60（秒）。推奨: 6-10"
    },
    "volume": {
      "type": "number",
      "minimum": -60,
      "maximum": 0,
      "description": "全体音量（dB）。推奨: -18 to -10"
    },
    "buildSpeed": {
      "type": "number",
      "minimum": 10,
      "maximum": 60,
      "description": "ビルド速度（分）。推奨: 20-40"
    },
    "orchestraEnabled": {
      "type": "boolean",
      "description": "オーケストラレイヤー有効化（オプション）"
    }
  },
  "required": ["drumProbability", "reverbTime", "volume", "buildSpeed"]
}
```

### ストレージ

- **ファイル形式**: JSON
- **デフォルト配置**: `~/.config/man-of-steel-soundtrack/config.json`
- **カスタム配置**: CLI引数 `--config <path>`で指定可能

### ライフサイクル

1. **起動時読み込み**: CLIコマンド`soundtrack start`実行時
2. **バリデーション**: JSON Schemaで検証、無効な値はデフォルトへフォールバック
3. **適用**: TidalCycles/SuperColliderに送信（OSC経由）
4. **再起動時更新**: ユーザーが設定変更後、`soundtrack stop && soundtrack start`で反映

---

## Entity: AudioPattern

### 説明
TidalCyclesで生成されるリズム・音色・確率パターンの定義。低域ドラムの反復や、3:2/5:4のサブ・ポリメータを含みます。

### フィールド

| フィールド名 | 型 | 必須 | 範囲/制約 | デフォルト値 | 説明 |
|-------------|-----|------|---------|------------|------|
| `patternId` | string | Yes | UUID | auto-generated | パターンの一意識別子 |
| `probability` | number | Yes | 0.0〜1.0 | 0.2 | イベント発生確率（0.2 = 20%） |
| `patternLength` | number | Yes | 1〜16 | 4 | パターンのサイクル長（拍数） |
| `timbreId` | string | Yes | enum | "bass_drum" | 音色ID（bass_drum, sub_bass, pad等） |
| `polymeterRatio` | string | No | "3:2", "5:4", null | null | サブ・ポリメータ比率（オプション） |
| `velocityRange` | object | Yes | min/max: 0-127 | {"min": 60, "max": 90} | MIDI velocity範囲（音量バリエーション） |

### Relationships

- **1:N with BuildPhase**: 各BuildPhaseは複数のAudioPatternを持つ
- **N:1 with UserConfig**: すべてのAudioPatternは1つのUserConfigを参照

### State Transitions

```
[Inactive] --start--> [Active] --density_change--> [Active (updated)]
                         |
                      stop
                         v
                    [Inactive]
```

### 実装例（Haskell/TidalCycles）

```haskell
-- AudioPattern定義例
let bassDrum = s "bd*4" # gain 0.7 # room 0.8
              # room_size 0.95 # delay 0
              # pan (slow 8 $ sine)

    -- 確率20%でドラム発生（UserConfig.drumProbability）
    probabilisticDrum = degradeBy 0.8 bassDrum

    -- 3:2ポリメータ（10%確率で混入）
    polymeter32 = stack [
      bassDrum,
      every 10 (const $ slow 1.5 bassDrum) bassDrum
    ]
```

---

## Entity: ReverbProfile

### 説明
SuperColliderで管理される残響設定。巨大ホール残響（T60=6-10秒）と低域カットオフを定義します。

### フィールド

| フィールド名 | 型 | 必須 | 範囲/制約 | デフォルト値 | 説明 |
|-------------|-----|------|---------|------------|------|
| `profileId` | string | Yes | UUID | auto-generated | 残響プロファイルの一意識別子 |
| `reverbTime` | number | Yes | 2.0〜15.0 | 8.0 | T60減衰時間（秒）。UserConfig.reverbTimeから設定 |
| `size` | number | Yes | 0.0〜1.0 | 0.95 | ホールサイズパラメータ（0.9以上推奨） |
| `predelay` | number | Yes | 0.0〜0.1 | 0.02 | プリディレイ（秒）。短めで巨大空間を演出 |
| `lowpassCutoff` | number | Yes | 100〜500 | 200 | ローパスフィルタカットオフ周波数（Hz）。低域濁り防止 |
| `damping` | number | Yes | 0.0〜1.0 | 0.5 | 高周波減衰率（0 = なし、1 = 完全減衰） |

### Validation Rules

- `reverbTime`が6秒未満の場合、警告を表示（「推奨範囲は6-10秒です」）
- `size`が0.9未満の場合、警告を表示（「巨大空間感には0.9以上を推奨」）
- `lowpassCutoff`が200Hz超の場合、低域の濁りが減少する可能性を通知

### Relationships

- **1:1 with UserConfig**: UserConfig.reverbTimeがReverbProfile.reverbTimeに反映

### 実装例（SuperCollider）

```supercollider
SynthDef(\hallReverb, {
    arg in=0, out=0, reverbTime=8.0, size=0.95,
        predelay=0.02, lpfFreq=200, damp=0.5;
    var sig, wet;

    // 入力信号（TidalCyclesから）
    sig = In.ar(in, 2);

    // プリディレイ
    sig = DelayN.ar(sig, 0.1, predelay);

    // JPverb（巨大ホール残響）
    wet = JPverb.ar(sig, reverbTime, damp, size);

    // 低域カット（200Hz以下を減衰）
    wet = BLowPass.ar(wet, lpfFreq, 1.0);

    // 出力
    Out.ar(out, wet);
}).add;
```

---

## Entity: BuildPhase

### 説明
20-40分の時間単位で定義される音楽的セクション。密度パラメータやオーケストラ有効/無効を時間経過とともに変化させます。

### フィールド

| フィールド名 | 型 | 必須 | 範囲/制約 | デフォルト値 | 説明 |
|-------------|-----|------|---------|------------|------|
| `phaseId` | string | Yes | UUID | auto-generated | ビルドフェーズの一意識別子 |
| `startTime` | number | Yes | 0〜7200 | 0 | 開始時刻（秒）。0 = 再生開始時 |
| `endTime` | number | Yes | 0〜7200 | 1800 | 終了時刻（秒）。1800 = 30分後 |
| `densityParameter` | number | Yes | 0.0〜1.0 | 0.15 | パターン密度（0.15 = 15%、0.25 = 25%等） |
| `orchestraEnabled` | boolean | No | true/false | false | このフェーズでオーケストラレイヤーを有効化するか |
| `description` | string | No | max 100 chars | "" | フェーズの説明（例：「静かな導入部」「緩やかな高揚」） |

### Validation Rules

- `endTime`は`startTime`より大きい必要がある
- 2時間（7200秒）のセッション内で、最低3つのBuildPhaseを推奨（例：0-30分、30-60分、60-120分）
- `densityParameter`が0.3を超える場合、集中を妨げる可能性を警告

### Relationships

- **1:N with AudioPattern**: 各BuildPhaseは複数のAudioPatternの密度を変更
- **N:1 with UserConfig**: UserConfig.buildSpeedが各BuildPhaseの長さに影響

### State Transitions

```
[Waiting] --timer_trigger--> [Active] --timer_end--> [Completed]
    ^                                                     |
    |___________________next phase_____________________|
```

### 実装例（Python Scheduler）

```python
import schedule
import time
from pythonosc import udp_client

# SuperColliderへのOSCクライアント
client = udp_client.SimpleUDPClient("127.0.0.1", 57120)

# BuildPhase定義
phases = [
    {"startTime": 0, "endTime": 1800, "density": 0.15, "description": "静かな導入部"},
    {"startTime": 1800, "endTime": 3600, "density": 0.25, "description": "緩やかな高揚"},
    {"startTime": 3600, "endTime": 7200, "density": 0.20, "description": "安定した持続"}
]

def activate_phase(phase):
    print(f"Activating: {phase['description']}")
    client.send_message("/density", phase["density"])
    if phase.get("orchestraEnabled", False):
        client.send_message("/orchestra", 1)
    else:
        client.send_message("/orchestra", 0)

# スケジュール設定
for phase in phases:
    delay_minutes = phase["startTime"] / 60
    schedule.every(delay_minutes).minutes.do(activate_phase, phase)

# 実行ループ
while True:
    schedule.run_pending()
    time.sleep(60)  # 1分ごとにチェック
```

---

## エンティティ関係図

```
UserConfig (1)
    |
    |---(1:N)---> AudioPattern (N)
    |                 |
    |                 |---(N:1)---> BuildPhase (1)
    |                                     |
    |---(1:1)---> ReverbProfile (1)      |
                                          |
                                   (時間トリガー)
```

---

## データフロー

1. **起動時**:
   - `UserConfig` をJSON読み込み → バリデーション
   - `ReverbProfile` を `UserConfig.reverbTime` から生成
   - `BuildPhase` リストを `UserConfig.buildSpeed` に基づいて生成
   - `AudioPattern` を初期 `BuildPhase.densityParameter` で生成

2. **実行中**:
   - `BuildPhase` の `startTime` に達したら → `AudioPattern.probability` を更新
   - ユーザーが設定変更 → 再起動が必要（ホットリロードは未対応）

3. **エラー時**（グレースフルデグレーデーション）:
   - `ReverbProfile` を無効化（残響なし）
   - `AudioPattern.timbreId` を "bass_drum" のみに制限
   - `BuildPhase.orchestraEnabled` を強制的に `false`

---

## ストレージとパーシステンス

| エンティティ | ストレージ形式 | 配置 | 永続化 |
|------------|--------------|------|--------|
| UserConfig | JSON file | `~/.config/man-of-steel-soundtrack/config.json` | Yes |
| AudioPattern | メモリ（Haskell） | TidalCyclesランタイム | No（起動時生成） |
| ReverbProfile | メモリ（sclang） | SuperColliderランタイム | No（起動時生成） |
| BuildPhase | JSON file | `~/.config/man-of-steel-soundtrack/phases.json` | Yes（オプション） |

---

## 拡張性

### P3（オーケストラレイヤー）での追加フィールド

**UserConfig**:
- `orchestraMidiPort`: string（例：`"IAC Driver Bus 1"`）
- `orchestraVolume`: number（dB、推奨 -18以下）

**AudioPattern**:
- `orchestraVoice`: string（例：`"strings_sustain"`, `"brass_sostenuto"`）
- `orchestraPitch`: string（例：`"C3"`, `"G4"`）

---

## 次のステップ

Phase 1の続き：
- **contracts/**: CLI command仕様、JSON Schema詳細
- **quickstart.md**: 初回セットアップガイド
