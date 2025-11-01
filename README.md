# Man of Steel風シネマティック・アンビエント音源システム 🎵

映画「Man of Steel」のHans Zimmerサウンドトラックに着想を得た、2時間連続のシネマティック・アンビエント音源生成システム

## 📖 概要

TidalCycles（Haskell）とSuperCollider（sclang）を組み合わせ、低域推進力と巨大ホール残響を特徴とする作業用BGMを提供します。Python CLIラッパーにより、音源作成初心者でも簡単に起動・設定が可能です。

## 🚀 クイックスタート

詳細なセットアップガイドは [quickstart.md](specs/001-cinematic-ambient-soundtrack/quickstart.md) を参照してください。

```bash
# 1. 依存関係インストール
pip install -r requirements.txt
pip install -e .

# 2. 初期設定
soundtrack init

# 3. 起動
soundtrack start

# 4. ステータス確認
soundtrack status

# 5. 停止
soundtrack stop
```

## 📂 リポジトリ構造

```
Man-Of-Steel-Soundtrack/
│
├── README.md                              # このファイル - プロジェクト概要とクイックスタート
├── setup.py                               # Python パッケージ設定 - CLIインストール用
├── requirements.txt                       # Python依存関係リスト - pip install用
│
├── src/                                   # ソースコードディレクトリ
│   ├── cli/                              # Python CLI実装
│   │   ├── __init__.py                   # ✅ Pythonパッケージ初期化 - バージョン情報
│   │   ├── soundtrack.py                 # ✅ メインCLIエントリポイント - click実装（init, start, stop, status, validate-config）
│   │   ├── config.py                     # ✅ JSON設定ローダー・バリデーター - UserConfigクラス、JSON Schema検証
│   │   ├── runtime.py                    # ✅ SuperCollider/Tidalプロセス起動・監視・グレースフルデグレード
│   │   ├── scheduler.py                  # ✅ ビルドフェーズスケジューラ - OSC送信、フェーズと密度の自動管理
│   │   ├── monitor.py                    # ✅ CPU/メモリ監視 - psutil使用、パフォーマンス警告
│   │   └── utils.py                      # ✅ ユーティリティ関数 - カラーログ、PID管理、プロセス監視
│   │
│   ├── tidal/                            # TidalCycles実装（Haskell）
│   │   ├── Boot.hs                       # ✅ TidalCycles起動スクリプト - SuperCollider接続、100BPM
│   │   ├── Runner.hs                     # ✅ 自動実行ランナー - config/phasesを読み込みd1へ適用
│   │   ├── Patterns.hs                   # ✅ オーディオパターン定義 - ドラム疎密、3フェーズプリセット
│   │   ├── Polymeter.hs                  # ✅ ポリメーターヘルパー - 3:2, 5:4リズム、ランダム適用
│   │   └── Config.hs                     # ✅ JSON設定読み込み - Haskell側、Aeson使用
│   │
│   ├── supercollider/                    # SuperCollider実装（sclang）
│   │   ├── startup.scd                   # ✅ SuperCollider起動スクリプト - 48kHz, 512buffer, JPverb初期化
│   │   ├── synthdefs.scd                 # ✅ SynthDef定義 - BassDrum (40-80Hz), HallReverb (T60=8s), フォールバックループ
│   │   └── osc_handlers.scd              # ✅ OSCメッセージハンドラ - /density, /drumProbability, /fallback/enable など対応
│   │
│   └── lib/                              # 共有ライブラリ
│       └── schemas/                      # JSON Schemaファイル
│           └── config-schema.json        # ✅ 設定ファイルバリデーションスキーマ - drumProbability等の型・範囲定義
│
├── tests/                                # テストディレクトリ
│   ├── unit/                            # ユニットテスト（Python pytest）
│   │   ├── test_config.py               # (未作成) 設定バリデーションテスト
│   │   ├── test_cli.py                  # (未作成) CLIコマンドテスト
│   │   └── test_utils.py                # (未作成) ユーティリティテスト - PID管理等
│   │
│   ├── integration/                     # 統合テスト
│   │   ├── test_full_flow.sh            # ✅ CLIフルフローテスト - init→start→status→stop
│   │   ├── test_performance.py          # ✅ 2時間ストレステスト - CLI経由でCPU/メモリ測定
│   │   └── measure_lufs.sh              # (手動) ラウドネス測定手順 - LUFS -12〜-10確認
│   │
│   └── fixtures/                        # テストデータ
│       ├── valid_config.json            # (未作成) 有効な設定ファイルサンプル
│       └── invalid_config.json          # (未作成) 無効な設定ファイルサンプル
│
├── docs/                                # ドキュメントディレクトリ
│   ├── FAQ.md                           # (未作成) よくある質問
│   ├── ARCHITECTURE.md                  # (未作成) アーキテクチャ図・技術詳細
│   ├── TROUBLESHOOTING.md               # (未作成) トラブルシューティングガイド
│   └── ORCHESTRA_SETUP.md               # (未作成) オーケストラレイヤー設定ガイド（P3）
│
├── specs/                               # 仕様・計画ドキュメント
│   └── 001-cinematic-ambient-soundtrack/
│       ├── spec.md                      # 機能仕様 - ユーザーストーリー、要件
│       ├── plan.md                      # 実装計画 - 技術スタック、アーキテクチャ
│       ├── tasks.md                     # タスクリスト - 69タスクの詳細
│       ├── research.md                  # 技術調査 - 10の技術決定
│       ├── data-model.md                # データモデル - 4エンティティ定義
│       ├── quickstart.md                # セットアップガイド - 30分で起動
│       ├── contracts/
│       │   ├── cli-commands.md          # CLIコマンド仕様 - 全5コマンド
│       │   └── config-schema.json       # JSON Schema - 設定バリデーション
│       └── checklists/
│           └── requirements.md          # 品質チェックリスト
│
└── .gitignore                           # (未作成) Git除外設定

# 実行時に作成されるユーザー設定（~/.config/）
~/.config/man-of-steel-soundtrack/
├── config.json                          # ユーザー設定 - drumProbability, reverbTime等
├── phases.json                          # ビルドフェーズ定義 - 3〜4フェーズ
└── soundtrack.pid                       # プロセスID - soundtrack起動中のみ存在
```

## 🎯 主要機能

### P1: 基本再生（MVP）
- ✅ 2時間連続再生とシームレスな自動ループ
- ✅ 低域ドラムパターン（40-80Hz）
- ✅ 巨大ホール残響（T60=6-10秒）
- ✅ ビルドフェーズによる緩やかな変化（20-40分ごと）
- ✅ SuperColliderフォールバックループ（TidalCyclesが停止しても基本ドラム継続）

### P2: カスタマイズ
- ✅ JSON設定ファイルによるパラメータ調整
- ✅ ドラム確率、残響時間、音量、ビルド速度の変更
- ✅ 設定バリデーション with 推奨範囲警告
- ✅ 風景コメント付き設定ファイル生成
- ✅ 4つのサンプル設定（minimal, dynamic, balanced, invalid）

### P3: オーケストラレイヤー（上級者向け）
- ⏳ 外部VST/AU音源統合
- ⏳ MIDI経由での弦・金管レイヤー追加
- ⏳ -18dB以下のバックグラウンド和声色

## 🛠 技術スタック

| レイヤー | 技術 | 用途 |
|---------|------|------|
| パターン生成 | TidalCycles 1.9.4+ (Haskell) | リズムパターン、ポリメーター |
| 音響合成 | SuperCollider 3.13+ (sclang) | SynthDef、リバーブ、音響処理 |
| CLI & 制御 | Python 3.10+ | ユーザーIF、設定管理、OSC通信 |
| プロセス間通信 | OSC (Open Sound Control) | Python→SuperCollider/TidalCycles |
| 設定管理 | JSON + JSON Schema | 初心者フレンドリーな設定ファイル |

## 📊 パフォーマンス目標

- **CPU使用率**: 平均15%以下（2時間連続）
- **メモリ使用量**: 500MB以下
- **オーディオレイテンシ**: ~12ms（バッファサイズ512 @ 48kHz）
- **ラウドネス**: -12〜-10 LUFS

## 🎓 初心者向けサポート

すべてのコードに以下を含む詳細コメントを記載：
- **各パラメータの意味と音響的影響**
  - 例：「確率20% = 5秒に1回程度ドラムが鳴る」
- **音を風景でイメージできる例**
  - 例：「残響時間8秒 = 大聖堂の中で音が響くような壮大な空間感」
  - 例：「確率10% = 静かな夜の森に時折響く遠雷のような穏やかさ」
- **推奨範囲と範囲外の影響**

## 📝 開発状況

### ✅ 完了
**Phase 1: Setup (5/5 tasks)** ✅
- [x] プロジェクト構造作成（src/, tests/, docs/）
- [x] Python依存関係定義（requirements.txt）
- [x] Pythonパッケージ設定（setup.py）
- [x] .gitignore作成（Python, Haskell, SuperCollider）
- [x] JSON Schema配置（config-schema.json）

**Phase 2: Foundational (5/5 tasks)** ✅
- [x] JSON設定ローダー・バリデーター（config.py）
- [x] UserConfig クラス（デフォルト値、型定義）
- [x] CLI ベース構造（soundtrack.py with click）
- [x] ロギングユーティリティ（カラー出力、INFO/WARNING/ERROR）
- [x] PIDファイル管理（create/read/delete PID）

**Phase 3: User Story 1 (22/22 tasks)** ✅ **MVP完成！**
- [x] **SuperCollider SynthDefs (3タスク)**:
  - startup.scd (48kHz, 512buffer, JPverb自動起動)
  - synthdefs.scd (BassDrum 40-80Hz, HallReverb T60=8s, 風景コメント付き)
  - osc_handlers.scd (OSC /reverbTime, /volume, /mix, /orchestra対応)
- [x] **TidalCycles Patterns (4タスク)**:
  - Boot.hs (SuperCollider接続、100BPM設定)
  - Patterns.hs (疎密ドラムパターン、3フェーズプリセット、風景コメント)
  - Polymeter.hs (3:2, 5:4ポリメーター、ランダム適用)
  - Config.hs (JSON読み込み、Aeson使用)
- [x] **Build Phase Scheduler (4タスク)**:
  - BuildPhaseクラス（density, 時間範囲）
  - PhaseScheduler（OSC送信、2時間自動ループ）
  - デフォルトphases.json生成
  - Auto-loop実装（2時間後Phase 1に戻る）
- [x] **Monitoring (2タスク)**:
  - monitor.py (CPU/メモリ監視、パフォーマンス警告)
  - start commandに10分ごとのパフォーマンスログ統合
- [x] **CLI Commands (5タスク)**:
  - init (設定ファイル・ディレクトリ作成)
  - validate-config (JSON Schema検証、警告表示)
  - start (スケジューラ・モニター起動、Ctrl+C停止)
  - stop (SIGTERM送信、グレースフルシャットダウン)
  - status (PID確認、稼働時間、CPU/メモリ表示、JSON出力)
- [x] **Documentation (3タスク)**:
  - 全Pythonコードに風景コメント
  - 全Haskellコードに風景コメント
  - 全SuperColliderコードに風景コメント

**作成済みファイル** (合計14ファイル):
- Python: `__init__.py`, `config.py`, `soundtrack.py`, `utils.py`, `scheduler.py`, `monitor.py`
- Haskell: `Boot.hs`, `Patterns.hs`, `Polymeter.hs`, `Config.hs`
- SuperCollider: `startup.scd`, `synthdefs.scd`, `osc_handlers.scd`
- Schema: `config-schema.json`

### ✅ Phase 4完了: カスタマイズ機能強化（P2）
**Phase 4: User Story 2 (P2) - 6/10 tasks completed** ✅

完了したタスク:
- [x] T033: JSON Schemaバリデーション強化（範囲警告追加）
- [x] T034: カラー警告表示実装（validate-config）
- [x] T035: --strictフラグ追加（警告をエラー扱い）
- [x] T039: advanced設定セクション対応（polymeterProbability, bufferSize, lowpassCutoff）
- [x] T041: サンプル設定ファイル作成（minimal, dynamic, balanced, invalid）
- [x] T042: デフォルト設定ファイルにコメント追加（風景的イメージ説明）

残タスク（オプション）:
- [ ] T036-T038: 動的設定リロード（OSC経由でパラメータ変更）
- [ ] T040: advanced.bufferSizeをSuperCollider起動時に適用

**新機能**:
- 📊 詳細なバリデーション警告（推奨範囲外の設定を検出）
- 🎨 カラーコンソール出力（エラー=赤、警告=黄色）
- 📝 風景コメント付き設定ファイル（初心者フレンドリー）
- 📁 4つのサンプル設定（minimal, dynamic, balanced, invalid）

**追加ファイル**（Phase 4）:
- `tests/fixtures/minimal_config.json` - 静かな作業環境向け
- `tests/fixtures/dynamic_config.json` - エネルギッシュな作業向け
- `tests/fixtures/balanced_config.json` - バランスの取れた推奨設定
- `tests/fixtures/invalid_config.json` - バリデーションテスト用

### ✅ Phase 5完了: オーケストラレイヤー（P3）
**Phase 5: User Story 3 (P3) - 13/13 tasks completed** ✅

完了したタスク:
- [x] T043-T051: Orchestra MIDI integration（MIDI port enumeration, TidalCycles patterns, OSC handlers）
- [x] T052-T053: Graceful degradation & error handling
- [x] T054-T055: Documentation（ORCHESTRA_SETUP.md, TROUBLESHOOTING.md）

**新機能**:
- 🎻 外部VST/AU音源統合（Spitfire Audio BBC SO対応）
- 🎺 Strings/Brass sustain patterns（-18dB background layer）
- 📡 MIDI port validation & enumeration
- ⚠️ Graceful degradation（MIDI失敗時も基本audio継続）

**追加ファイル**（Phase 5）:
- `docs/ORCHESTRA_SETUP.md` - オーケストラレイヤー詳細セットアップ
- `docs/TROUBLESHOOTING.md` - 総合トラブルシューティング

### ✅ Phase 6完了: Integration Testing
**Phase 6: Integration Testing - 4/4 tasks completed** ✅

完了したタスク:
- [x] T056: Full flow integration test（test_full_flow.sh）
- [x] T057: 2-hour performance stress test（test_performance.py）
- [x] T058: LUFS measurement script（measure_lufs.sh）
- [x] T059: 24-hour memory leak test（test_memory_leak.py）

**追加ファイル**（Phase 6）:
- `tests/integration/test_full_flow.sh` - 基本フロー検証
- `tests/integration/test_performance.py` - CPU/メモリ測定
- `tests/integration/measure_lufs.sh` - ラウドネス測定
- `tests/integration/test_memory_leak.py` - 長期安定性検証

### 🎯 次のステップ
**Phase 7: Polish & Cross-Cutting Concerns** 🚀
- [ ] Phase 7: Polish - 10タスク（FAQ, Architecture diagram, Unit tests, Security hardening）

### ⏳ 未着手
- [ ] Phase 7: Polish - 10タスク（ドキュメント、ユニットテスト、コードクリーンアップ）

詳細は [tasks.md](specs/001-cinematic-ambient-soundtrack/tasks.md) を参照

## 📄 ライセンス

MIT License

## 🤝 貢献

Issue報告やプルリクエストを歓迎します！

---

**作成日**: 2025-10-31
**バージョン**: 1.0.0-alpha
**仕様書**: [specs/001-cinematic-ambient-soundtrack/](specs/001-cinematic-ambient-soundtrack/)
