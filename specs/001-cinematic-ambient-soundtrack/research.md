# Research: Man of Steel風シネマティック・アンビエント音源システム

**Date**: 2025-10-31
**Feature**: 001-cinematic-ambient-soundtrack
**Phase**: 0 (Outline & Research)

## 研究対象の明確化

このプロジェクトは、TidalCycles + SuperColliderを使用した2時間連続のシネマティック・アンビエント音源生成システムです。以下の技術的決定事項と代替案を調査しました。

---

## 1. プログラミング言語とランタイム環境

### Decision: Haskell (TidalCycles) + sclang (SuperCollider) + Bash/Python (CLI wrapper)

**Rationale**:
- **TidalCycles**はHaskellベースのライブコーディング環境で、パターン記述に特化
- **SuperCollider**（sclang）は音響合成とリアルタイム処理に最適
- **CLI wrapper**はBashまたはPythonで実装し、初心者向けの簡易起動スクリプトを提供

**Alternatives Considered**:
1. **Pure Data (Pd) + Python**: グラフィカルなビジュアルプログラミングだが、長時間の構成記述が不便
2. **Max/MSP**: 強力だが商用ライセンスが必要、macOS専用
3. **Sonic Pi**: 初心者向けだが、2時間スケールの細かな制御が困難

**Technology Versions**:
- Haskell: GHC 9.2以降（TidalCycles 1.9.4が要求）
- TidalCycles: 1.9.4以降
- SuperCollider: 3.13以降
- Python: 3.10以降（CLI wrapper用）

---

## 2. JSON設定ファイルの管理

### Decision: Python `json`モジュール + JSON Schema バリデーション

**Rationale**:
- 標準ライブラリで軽量、初心者にも理解しやすい
- JSON Schemaでパラメータ範囲のバリデーションを実装
- TidalCyclesのHaskellコードから読み込み可能（`aeson`ライブラリ）

**Alternatives Considered**:
1. **TOML**: Pythonで扱いやすいが、TidalCycles（Haskell）での標準サポートが薄い
2. **YAML**: 人間可読性が高いが、インデントエラーのリスクがあり初心者に不向き
3. **環境変数**: 構造化データの表現が困難

**Implementation Details**:
```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "properties": {
    "drumProbability": {"type": "number", "minimum": 0, "maximum": 100},
    "reverbTime": {"type": "number", "minimum": 2, "maximum": 15},
    "volume": {"type": "number", "maximum": 0},
    "buildSpeed": {"type": "number", "minimum": 10}
  },
  "required": ["drumProbability", "reverbTime", "volume", "buildSpeed"]
}
```

---

## 3. コマンドラインインターフェース (CLI)

### Decision: Python `click`ライブラリ + systemd/launchd バックグラウンド管理

**Rationale**:
- **click**: Pythonの標準的なCLIフレームワーク、サブコマンド実装が容易
- **プロセス管理**: macOSでは`launchd`を使用してバックグラウンド実行
- ユーザーは`soundtrack start/stop/status`で直感的に操作可能

**Alternatives Considered**:
1. **argparse**: Python標準だが、サブコマンド実装が冗長
2. **typer**: モダンだが依存関係が増える
3. **直接Bash**: シンプルだが、エラーハンドリングとJSON読み込みが困難

**CLI Commands Structure**:
```bash
soundtrack start [--config path/to/config.json]
soundtrack stop
soundtrack status
soundtrack validate-config [--config path/to/config.json]
```

---

## 4. 2時間音源の構成管理

### Decision: 時間ベースのフェーズ切り替え（Haskell関数 + cron/scheduled tasks）

**Rationale**:
- TidalCyclesのパターンは無限ループ可能だが、20-40分スケールの変化には外部トリガーが必要
- **アプローチ1（推奨）**: Pythonスクリプトが20-40分ごとにTidalCyclesのパターン密度パラメータを更新（OSC/MIDI経由）
- **アプローチ2**: Haskellの`IO ()`アクションで`threadDelay`を使い、時間経過で`cps`や確率パラメータを変更

**Alternatives Considered**:
1. **完全な2時間パターンをプリレンダリング**: 柔軟性がなく、ファイルサイズが巨大（非推奨）
2. **手動コード更新**: ユーザーが20分ごとにコードを変更（現実的でない）
3. **機械学習による自動生成**: 複雑すぎ、Out of Scope

**Implementation Approach**:
```python
# Python側のスケジューラ例
import schedule
import time
from pythonosc import udp_client

client = udp_client.SimpleUDPClient("127.0.0.1", 57120)  # SuperCollider

def update_density_phase_1():
    client.send_message("/density", 0.15)  # 15%

def update_density_phase_2():
    client.send_message("/density", 0.25)  # 25%

schedule.every(30).minutes.do(update_density_phase_1)
schedule.every(60).minutes.do(update_density_phase_2)
```

---

## 5. 巨大リバーブの実装

### Decision: SuperColliderの`JPverb` UGen + `FreeVerb2`

**Rationale**:
- **JPverb**: T60（減衰時間）6-10秒の巨大ホール残響に最適
- **FreeVerb2**: ステレオ処理、低CPU負荷
- 低域カットオフ（200Hz）は`BLowPass4` UGenで実装

**Alternatives Considered**:
1. **GVerb**: 古いアルゴリズム、CPU負荷が高い
2. **外部VST/AU**: TidalCycles/SuperCollider統合が複雑
3. **コンボリューション・リバーブ**: 高品質だがメモリ消費が500MBを超える可能性

**SuperCollider SynthDef Example**:
```supercollider
SynthDef(\hallReverb, {
    arg in, reverbTime=8, size=0.95, damp=0.5, lpfFreq=200;
    var sig, wet;
    sig = In.ar(in, 2);
    wet = JPverb.ar(sig, reverbTime, damp, size);
    wet = BLowPass.ar(wet, lpfFreq);  // 低域カット
    Out.ar(0, wet);
}).add;
```

---

## 6. CPU・メモリ最適化

### Decision: SuperColliderのバッファサイズ調整 + Haskellの遅延評価活用

**Rationale**:
- **目標**: CPU 15%以下、メモリ500MB以下
- **バッファサイズ**: 512サンプル（レイテンシ〜12ms）で安定
- **SynthDef事前コンパイル**: 起動時に全UGenをロード、リアルタイム計算を最小化
- **Haskellの遅延評価**: TidalCyclesのパターンは必要時のみ評価

**Alternatives Considered**:
1. **低レイテンシモード（128サンプル）**: CPU負荷が30%超え、非現実的
2. **オフラインレンダリング**: リアルタイム性が失われる

**Monitoring Strategy**:
- `top`コマンドでCPU使用率を10分ごとに記録
- SuperColliderの`s.avgCPU`で内部負荷を監視

---

## 7. グレースフルデグレーデーション

### Decision: try-except + 段階的機能無効化

**Rationale**:
- **エラー検出**: SuperColliderの`Server.killAll`でクラッシュ時に全Synthを停止
- **フォールバック**: 残響とオーケストラレイヤーを無効化、基本ドラムのみ再生
- **復旧試行**: 5分間隔で完全機能への復帰を試みる（Pythonの`schedule`）

**Error Handling Flow**:
```
1. エラー検出（例：メモリ不足、scsynth crash）
2. 残響SynthDef無効化
3. オーケストラMIDI出力停止
4. 基本ドラムパターンのみ継続
5. エラー通知を標準エラー出力
6. 5分後に完全機能の再起動試行
```

---

## 8. オーケストラ音源統合（P3）

### Decision: MIDI出力 + VST/AUホスト（Carla）

**Rationale**:
- TidalCyclesはMIDI出力をネイティブサポート
- **Carla**（オープンソースVSTホスト）でSpitfire/EastWest音源を管理
- macOSの場合、Audio MIDI Setupで仮想MIDIバスを作成

**Alternatives Considered**:
1. **Direct VST integration in SuperCollider**: VSTPluginがあるが不安定
2. **Ableton Live**: ライセンス必要、自動化が困難
3. **サンプル再生**: 高品質オーケストラ音源の代替にならない

**MIDI Configuration**:
```bash
# macOSでの仮想MIDIバス作成
# Audio MIDI Setup.app → MIDI Studio → IAC Driver有効化
```

```haskell
-- TidalCycles MIDI設定例
m1 <- midiStream "IAC Driver Bus 1" 1 synthController
```

---

## 9. テスト戦略

### Decision: 統合テスト重視 + パフォーマンステスト

**Test Categories**:
1. **ユニットテスト**（Python CLI）: `pytest`で設定ファイルバリデーション
2. **統合テスト**: TidalCycles → SuperCollider → オーディオ出力の完全フロー
3. **パフォーマンステスト**: 2時間連続実行でCPU/メモリ測定
4. **主観的品質テスト**: テストユーザー（n=5）による評価

**Tools**:
- `pytest`: Python CLI unit tests
- `sox`: オーディオ出力のLUFS測定（`loudness`コマンド）
- `psutil`: CPU/メモリ使用量の自動記録

---

## 10. コードドキュメンテーションの自動化

### Decision: Haddock (Haskell) + Docstring (Python) + インラインコメント

**Rationale**:
- 初心者向けに「風景的イメージ」を含むコメントテンプレートを用意
- 例: `-- 確率20% = 5秒に1回程度ドラムが鳴る（静かな夜の森に時折響く遠雷のような穏やかさ）`

**Comment Template**:
```haskell
{-|
パラメータ: drumProbability
説明: ドラムイベントの発生確率（0.0〜1.0）
音響的影響: 0.2（20%）= 約5秒に1回のドラム
風景イメージ: 0.1 = 静かな夜の森に時折響く遠雷
            0.3 = 街の遠くで聞こえる工事音のような規則的な鼓動
推奨範囲: 0.1〜0.3（10〜30%）
範囲外: 0.5以上だと密集しすぎて集中を妨げる、0.05以下だと無音に近い
-}
drumProbability :: Double
drumProbability = 0.2
```

---

## 研究成果サマリー

| 技術領域 | 選定技術 | 主要な理由 |
|---------|---------|-----------|
| 音源生成エンジン | TidalCycles + SuperCollider | パターン記述とリアルタイム合成の最適組み合わせ |
| CLI | Python `click` | 初心者フレンドリー、macOS統合容易 |
| 設定管理 | JSON + JSON Schema | 標準的で検証可能 |
| リバーブ | SuperCollider JPverb | 低CPU、巨大ホール残響に最適 |
| 時間管理 | Python scheduler + OSC | 20-40分スケールの変化を外部制御 |
| エラーハンドリング | try-except + 段階的無効化 | 作業中断を最小化 |
| テスト | pytest + sox + psutil | 自動化と主観評価の組み合わせ |
| ドキュメント | Haddock + インラインコメント | 初心者向け風景的イメージ |

---

## 未解決の技術的課題

**なし**: すべての「NEEDS CLARIFICATION」項目が解決されました。

---

## 次のフェーズ

Phase 1（Design & Contracts）に進みます：
- data-model.md: AudioPattern, ReverbProfile, BuildPhase, UserConfig
- contracts/: CLI command spec, JSON config schema
- quickstart.md: インストールから初回起動まで
