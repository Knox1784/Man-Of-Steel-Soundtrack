# Implementation Plan: Man of Steel風シネマティック・アンビエント音源システム

**Branch**: `001-cinematic-ambient-soundtrack` | **Date**: 2025-10-31 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-cinematic-ambient-soundtrack/spec.md`

## Summary

このプロジェクトは、映画「Man of Steel」のHans Zimmerサウンドトラックに着想を得た、2時間連続のシネマティック・アンビエント音源生成システムです。TidalCycles（パターン記述）とSuperCollider（音響合成）を組み合わせ、低域推進力と巨大ホール残響を特徴とする作業用BGMを提供します。Python CLIラッパーにより、音源作成初心者でも簡単に起動・設定が可能です。

**主要技術アプローチ**:
- **音源生成**: TidalCycles（Haskell）でリズムパターン生成、SuperCollider（sclang）で音響合成とリバーブ処理
- **時間管理**: Pythonスケジューラで20-40分ごとのBuildPhase切り替え（OSC経由でSuperColliderに送信）
- **設定管理**: JSON形式の設定ファイル + JSON Schemaバリデーション
- **ユーザーインターフェース**: Python `click`によるCLI（`soundtrack start/stop/status`）
- **エラーハンドリング**: グレースフルデグレーデーション（残響無効化 → 基本ドラムのみ継続）

## Technical Context

**Language/Version**:
- Haskell: GHC 9.2+ (TidalCycles用)
- SuperCollider: sclang 3.13+
- Python: 3.10+

**Primary Dependencies**:
- TidalCycles: 1.9.4+
- SuperCollider: 3.13+ (JPverb, FreeVerb2 UGen)
- Python: `click` (CLI), `python-osc` (OSC通信), `schedule` (時間管理), `jsonschema` (バリデーション), `psutil` (モニタリング)

**Storage**:
- JSON設定ファイル: `~/.config/man-of-steel-soundtrack/config.json`
- ビルドフェーズ定義（オプション）: `~/.config/man-of-steel-soundtrack/phases.json`
- PIDファイル: `~/.config/man-of-steel-soundtrack/soundtrack.pid`

**Testing**:
- Python: `pytest` (CLI unit tests, JSON validation)
- SuperCollider: 手動統合テスト（音響出力確認）
- TidalCycles: REPL手動テスト
- パフォーマンステスト: `psutil`で2時間連続実行のCPU/メモリ測定
- 主観的品質テスト: テストユーザー（n=5）評価

**Target Platform**:
- macOS 12以降（M1チップまたはIntel Core i5以上、8GB RAM以上）
- Audio: CoreAudio（標準）またはJack Audio Connection Kit

**Project Type**: Single（モノリシック、CLI + ライブラリ統合）

**Performance Goals**:
- CPU使用率: 平均15%以下（2時間連続）
- メモリ使用量: 500MB以下
- オーディオレイテンシ: 〜12ms（バッファサイズ512サンプル @ 48kHz）
- ラウドネス統合値（LUFS）: -12〜-10

**Constraints**:
- リアルタイム音響処理（オフラインレンダリング不可）
- 24時間連続使用耐性（メモリリークなし）
- 急激な音量変化禁止（±6dB/10秒以下）
- ネットワーク不要（完全ローカル実行）

**Scale/Scope**:
- 2時間の音源構成（3〜4つのBuildPhase）
- 4つのエンティティ（UserConfig, AudioPattern, ReverbProfile, BuildPhase）
- 約5つのCLIコマンド（start, stop, status, validate-config, init）
- 初心者向け詳細コメント（コードの50%以上がコメント）

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Constitution Status**: `.specify/memory/constitution.md`がテンプレートのままであるため、このプロジェクト固有の憲法チェックはスキップします。将来的に`/speckit.constitution`コマンドで憲法を確立することを推奨します。

**基本的な品質原則**（暗黙）:
- ✅ **テストファーストアプローチ**: PyTestで設定バリデーションをテスト駆動開発
- ✅ **CLIインターフェース**: すべての機能がCLIから操作可能
- ✅ **観測可能性**: 標準出力/標準エラー出力への構造化ログ、`soundtrack status`でリアルタイム監視
- ✅ **シンプルさ**: 複雑さを最小化、初心者向けドキュメント重視

## Project Structure

### Documentation (this feature)

```text
specs/001-cinematic-ambient-soundtrack/
├── spec.md              # Feature specification (Phase: Specify)
├── plan.md              # This file (Phase: Plan)
├── research.md          # Technical research (Phase 0 output)
├── data-model.md        # Data model design (Phase 1 output)
├── quickstart.md        # Setup guide (Phase 1 output)
├── contracts/           # API/CLI contracts (Phase 1 output)
│   ├── cli-commands.md
│   └── config-schema.json
├── checklists/          # Quality checklists
│   └── requirements.md
└── tasks.md             # Implementation tasks (Phase 2 - NOT yet created)
```

### Source Code (repository root)

**Structure Decision**: Single projectタイプを選択（CLI + ライブラリ統合）。TidalCycles（Haskell）、SuperCollider（sclang）、Python CLIの3言語を統合するため、言語ごとにディレクトリを分離します。

```text
man-of-steel-soundtrack/
├── src/
│   ├── cli/                    # Python CLI (soundtrack command)
│   │   ├── __init__.py
│   │   ├── soundtrack.py       # Main CLI entry point (click)
│   │   ├── config.py           # JSON config loader + validator
│   │   ├── scheduler.py        # Build phase scheduler (python-osc)
│   │   ├── monitor.py          # CPU/memory monitoring (psutil)
│   │   └── utils.py            # Helpers
│   │
│   ├── tidal/                  # TidalCycles patterns (Haskell)
│   │   ├── Boot.hs             # TidalCycles boot script
│   │   ├── Patterns.hs         # Audio pattern definitions
│   │   ├── Polymeter.hs        # 3:2, 5:4 polyrhythm helpers
│   │   └── Config.hs           # Config reader (from JSON)
│   │
│   ├── supercollider/          # SuperCollider SynthDefs
│   │   ├── startup.scd         # SuperCollider startup script
│   │   ├── synthdefs.scd       # Reverb, drum synths
│   │   └── osc_handlers.scd    # OSC message handlers
│   │
│   └── lib/                    # Shared utilities
│       └── schemas/
│           └── config-schema.json  # JSON Schema for validation
│
├── tests/
│   ├── unit/                   # Python unit tests
│   │   ├── test_config.py      # Config validation tests
│   │   ├── test_cli.py         # CLI command tests
│   │   └── test_scheduler.py   # Scheduler logic tests
│   │
│   ├── integration/            # Integration tests
│   │   ├── test_full_flow.sh   # CLI → TidalCycles → SuperCollider
│   │   └── test_performance.py # 2-hour stress test
│   │
│   └── fixtures/               # Test data
│       ├── valid_config.json
│       └── invalid_config.json
│
├── docs/                       # Additional documentation
│   ├── FAQ.md
│   ├── ARCHITECTURE.md
│   └── TROUBLESHOOTING.md
│
├── setup.py                    # Python package setup
├── requirements.txt            # Python dependencies
├── .gitignore
└── README.md
```

**ディレクトリの役割**:
- `src/cli/`: Python CLIラッパー（エントリポイント、設定管理、OSC通信）
- `src/tidal/`: TidalCyclesのHaskellコード（パターン生成ロジック）
- `src/supercollider/`: SuperColliderのSynthDef定義とOSCハンドラ
- `src/lib/`: 言語間で共有される設定ファイル（JSON Schema等）
- `tests/`: 言語別ユニットテスト + 統合テスト

## Complexity Tracking

**Violations**: なし

このプロジェクトは3つの言語（Haskell, SuperCollider, Python）を統合していますが、これは以下の理由で正当化されます：
- **TidalCycles（Haskell）**: パターン記述言語として業界標準、代替不可
- **SuperCollider（sclang）**: リアルタイム音響合成のデファクトスタンダード、代替不可
- **Python CLI**: 初心者フレンドリーなラッパー、TidalCycles/SuperColliderを直接操作するのは非現実的

**シンプル化の試み**: 3言語統合は避けられないが、各言語の責任範囲を明確に分離し、インターフェース（OSC、JSON）を標準化することで複雑さを最小化しています。
