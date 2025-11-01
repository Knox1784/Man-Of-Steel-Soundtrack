# チーム向け：完全な環境再現プロンプト

> **目的**: このドキュメントをチームメンバーに送ることで、全く同じSpec-Kit開発環境を構築できます。

---

## 📋 このドキュメントの使い方

### 対象者
- プロジェクトに新規参加するチームメンバー
- 同じ開発環境を構築したいエンジニア
- AIエージェント（Claude Code等）

### 使用方法
1. **前提条件**を満たす
2. **手動セットアップ手順**を実行
3. **LLM向けプロンプト**をClaude Codeにコピー&ペースト
4. 自動生成されたファイルを確認

---

## ✅ 前提条件

### 必須ツール

```bash
# 1. uv（Pythonパッケージマネージャー）
curl -LsSf https://astral.sh/uv/install.sh | sh
uv --version  # 0.5.x以上

# 2. Python 3.10+（推奨3.11+）
python3 --version

# 3. Git
git --version

# 4. Claude Code CLI
# https://claude.ai/download からインストール
claude --version
```

---

## 🔧 手動セットアップ手順（必須）

### ステップ1: プロジェクトディレクトリに移動

```bash
cd /path/to/your/project
```

### ステップ2: spec-kit CLIをインストール

```bash
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git
```

### ステップ3: Claude Codeで初期化

```bash
echo y | specify init . --ai claude
```

### ステップ4: Codex CLI用コマンドをコピー

```bash
mkdir -p .codex/prompts
cp .claude/commands/speckit.*.md .codex/prompts/
```

### ステップ5: .gitignoreを設定

```bash
cat >> .gitignore << 'EOF'

# Spec-Kit
.claude/
.codex/
EOF
```

**ここまで完了したら、次のLLM向けプロンプトに進んでください。**

---

## 🤖 LLM向けプロンプト（Claude Codeにコピー&ペースト）

以下のプロンプトをそのまま**Claude Code**にコピー&ペーストしてください。

---

### 📝 プロンプト開始

```
私はSpec-Driven Development（SDD）を採用したプロジェクトを構築しています。このプロジェクトは、GitHubの公式spec-kitツールキットを使用し、以下のワークフローで開発を進めます：

**ワークフロー**:
- **Claude Code（あなた）**: 計画策定フェーズ（推論・計画立案）
- **Codex CLI**: 実装フェーズ（効率的な実装）
- **.specify/specs/**: 両CLIの「真実のソース」

---

## あなたのタスク

以下の4つのMarkdownファイルを**プロジェクトルート**に作成してください：

1. **SPEC_KIT_README.md**
2. **AGENTS.md**
3. **CLAUDE.md**
4. **codex.md**

---

## 公式参照情報

あなたが参照すべき公式ドキュメント：

### 1. GitHub Spec-Kit公式
- **URL**: https://github.com/github/spec-kit
- **参照**: README.md、spec-driven.md
- **重要項目**:
  - 4段階ワークフロー（Specify → Plan → Tasks → Implement）
  - .specify/ディレクトリ構造
  - 各種テンプレート

### 2. GitHub公式ブログ: Spec-Driven Development
- **URL**: https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/
- **重要項目**:
  - spec-kitの設計思想
  - 「仕様を実行可能な成果物として扱う」
  - 各フェーズで生成されたアーティファクトは次のフェーズに継承される

### 3. Anthropic: Claude Code Best Practices
- **URL**: https://www.anthropic.com/engineering/claude-code-best-practices
- **重要項目**:
  - 「探索 → 計画 → コード化 → コミット」ワークフロー
  - CLAUDE.mdファイルが自動読み込みされる
  - カスタムスラッシュコマンド（.claude/commands/）

### 4. OpenAI Codex CLI公式
- **URL**: https://developers.openai.com/codex/cli
- **GitHub**: https://github.com/openai/codex/blob/main/docs/prompts.md
- **重要項目**:
  - codex.mdファイルが自動読み込みされる
  - AGENTS.mdファイルが自動読み込みされる
  - カスタムプロンプト（~/.codex/prompts/）

### 5. Codex CLI - AGENTS.mdサポート
- **URL**: https://agents.md/
- **重要項目**:
  - AGENTS.mdはリポジトリルートから自動読み込み
  - 複数のAGENTS.mdをトップダウンでマージ
  - プロジェクト固有の指示を記載

---

## ファイル1: SPEC_KIT_README.md

以下の内容を含む**詳細な開発ガイド**を作成してください：

### 必須セクション

#### 1. プロジェクト概要
- Spec-Driven Development (SDD)の説明
- このプロジェクトのワークフロー: Claude Code（計画）→ Codex CLI（実装）

#### 2. 開発フロー
- **フェーズ1: Claude Codeで計画策定**
  - `/speckit.constitution` - プロジェクト原則確立
  - `/speckit.specify` - 機能仕様作成
  - `/speckit.plan` - 技術計画策定
  - `/speckit.tasks` - タスク分解
- **フェーズ2: Codex CLIで実装実行**
  - `/prompts:speckit.implement` - 実装実行

#### 3. 完全なディレクトリ構造
**重要**: 以下の構造を、各ファイル/ディレクトリの目的をコメントで記載してください：

\`\`\`
Man-Of-Steel-Soundtrack/
│
├── SPEC_KIT_README.md           # 本ファイル - 開発フロー全体のガイド
├── AGENTS.md                    # 全AIエージェント共通のプロジェクトコンテキスト
├── CLAUDE.md                    # Claude Code専用の実行指示
├── codex.md                     # Codex CLI専用の実行指示
│
├── .git/                        # Gitリポジトリ
├── .gitignore                   # Git除外設定
│
├── .claude/                     # Claude Code専用ディレクトリ
│   └── commands/                # Claude Codeスラッシュコマンド格納場所
│       ├── speckit.constitution.md   # /speckit.constitution コマンド定義
│       ├── speckit.specify.md        # /speckit.specify コマンド定義
│       ├── speckit.clarify.md        # /speckit.clarify コマンド定義
│       ├── speckit.plan.md           # /speckit.plan コマンド定義
│       ├── speckit.tasks.md          # /speckit.tasks コマンド定義
│       ├── speckit.implement.md      # /speckit.implement コマンド定義
│       ├── speckit.analyze.md        # /speckit.analyze コマンド定義
│       └── speckit.checklist.md      # /speckit.checklist コマンド定義
│
├── .codex/                      # Codex CLI専用ディレクトリ
│   └── prompts/                 # Codex CLIカスタムプロンプト格納場所
│       ├── speckit.constitution.md   # /prompts:speckit.constitution
│       ├── speckit.specify.md        # /prompts:speckit.specify
│       ├── speckit.clarify.md        # /prompts:speckit.clarify
│       ├── speckit.plan.md           # /prompts:speckit.plan
│       ├── speckit.tasks.md          # /prompts:speckit.tasks
│       ├── speckit.implement.md      # /prompts:speckit.implement
│       ├── speckit.analyze.md        # /prompts:speckit.analyze
│       └── speckit.checklist.md      # /prompts:speckit.checklist
│
└── .specify/                    # 【重要】両CLI共通の真実のソース
    │
    ├── memory/                  # プロジェクトの長期記憶
    │   └── constitution.md      # プロジェクト原則・品質基準・開発哲学
    │
    ├── specs/                   # 【最重要】全機能の仕様・計画・タスク
    │   └── 001-feature-name/    # 機能ごとのディレクトリ（数字は連番）
    │       ├── spec.md          # 機能仕様書（/speckit.specifyで生成）
    │       ├── plan.md          # 技術計画書（/speckit.planで生成）
    │       ├── tasks.md         # タスクリスト（/speckit.tasksで生成）
    │       ├── research.md      # 技術調査メモ
    │       ├── data-model.md    # データモデル定義
    │       ├── quickstart.md    # クイックスタートガイド
    │       └── contracts/       # APIコントラクト定義
    │
    ├── templates/               # 各種ドキュメントテンプレート
    │   ├── spec-template.md
    │   ├── plan-template.md
    │   ├── tasks-template.md
    │   ├── checklist-template.md
    │   └── agent-file-template.md
    │
    └── scripts/                 # 自動化スクリプト
        └── bash/
            ├── check-prerequisites.sh
            ├── common.sh
            ├── create-new-feature.sh
            ├── setup-plan.sh
            └── update-claude-md.sh
\`\`\`

#### 4. 重要ファイルの役割
- AGENTS.md: 全AIエージェントが自動読み込み
- CLAUDE.md: Claude Code起動時に自動読み込み
- codex.md: Codex CLI起動時に自動読み込み
- .specify/memory/constitution.md: プロジェクトの憲法
- .specify/specs/: 真実のソース（Claude Codeが生成、Codex CLIが参照）

#### 5. ファイルフローの仕組み
Claude Code → .specify/specs/ ← Codex CLI の図解

#### 6. オプションコマンド
- `/speckit.clarify` - 曖昧な要件の明確化
- `/speckit.analyze` - 成果物の一貫性チェック
- `/speckit.checklist` - 品質チェックリスト生成

#### 7. 推奨ワークフロー例
新機能開発の場合の具体的な手順

#### 8. 各CLIの強み
- **Claude Code**: 深い推論、複雑な計画立案、高コスト
- **Codex CLI**: 高速実装、コスト効率、低推論力

#### 9. 注意事項
- セキュリティ（.claude/の認証情報）
- ファイル同期（.claude/commands/ と .codex/prompts/）
- バージョン管理（.specify/specs/は必ずGit管理）

#### 10. AIチーム向けクイックリファレンス
計画確認、原則確認、コンテキスト確認のコマンド例

#### 11. 関連リソース
上記の公式ドキュメントへのリンク

---

## ファイル2: AGENTS.md

全AIエージェント（Claude Code、Codex CLI、Gemini CLI等）が起動時に自動読み込みする**共通コンテキスト**を作成してください。

### 冒頭のNote（必須）
\`\`\`markdown
> **Note for AI Agents**: このファイルは全AIエージェント（Claude Code、Codex CLI、Gemini CLI等）が起動時に自動的に読み込む共通コンテキストです。プロジェクト全体の方針、アーキテクチャ、規約を記載しています。
\`\`\`

### 必須セクション

#### 1. プロジェクト概要
- プロジェクト名: Man-Of-Steel-Soundtrack
- 目的: [ここにプロジェクトの目的を記載]
- 開発体制: Claude Code（計画）、Codex CLI（実装）

#### 2. アーキテクチャ方針
- 技術スタック: [使用言語、フレームワーク、DB、インフラ]
- 設計原則: シンプルさ、モジュール性、テスタビリティ、セキュリティファースト
- ディレクトリ構造の説明

#### 3. コーディング規約
- 一般規約（インデント、命名規則、コメント）
- コードスタイル（1行の文字数、関数の長さ、クラスの責務）
- エラーハンドリング

#### 4. テスト要件
- テスト戦略（単体、統合、E2E）
- テストカバレッジ目標（80%以上）
- テスト実行コマンド

#### 5. セキュリティ要件
- 必須対策（SQLインジェクション、XSS、CSRF、認証・認可、暗号化）
- 禁止事項（ハードコードされたパスワード、平文保存、直接クエリ）
- 環境変数管理

#### 6. 開発ワークフロー
- Spec-Driven Developmentの説明
- フェーズ1: 計画（Claude Code）
- フェーズ2: 実装（Codex CLI）
- 重要なルール（計画なしに実装しない、計画の更新、ドキュメント同期）

#### 7. ファイル配置ルール
- 仕様・計画・タスク: .specify/specs/XXX-feature-name/
- 実装コード: [プロジェクト固有]
- テストコード: [プロジェクト固有]

#### 8. 開発環境セットアップ
- 必須ツール
- セットアップ手順

#### 9. ドキュメント
- 必須ドキュメント一覧
- 機能ごとのドキュメント

#### 10. デバッグ・トラブルシューティング
- ログの確認方法
- よくある問題と解決策

#### 11. 協力ガイドライン（AIエージェント向け）
- Claude Code使用時の注意点
- Codex CLI使用時の注意点
- 両エージェント共通の注意点

#### 12. リソース
- 内部ドキュメント
- 外部リソース（公式ドキュメントへのリンク）

---

## ファイル3: CLAUDE.md

Claude Code専用指示書（Claude Code起動時に自動読み込み）を作成してください。

### 冒頭のNote（必須）
\`\`\`markdown
> **Note**: このファイルはClaude Code起動時に自動的に読み込まれます。Claude Code固有の実行指示を記載しています。
\`\`\`

### 必須セクション

#### 1. あなたの役割
- **計画策定フェーズ**を担当
- 主な責務: 深い推論、高品質な計画、リスク分析、タスク分解
- **実装は担当しない**（Codex CLIが担当）

#### 2. 必須ワークフロー
各ステップの詳細を記載：

**ステップ1: プロジェクト原則の確立（初回のみ）**
- コマンド: `/speckit.constitution`
- 生成内容: 品質基準、セキュリティ要件、テスト戦略、開発哲学
- 保存先: `.specify/memory/constitution.md`

**ステップ2: 機能仕様の作成**
- コマンド: `/speckit.specify`
- 重要: 「何を」「なぜ」に焦点、技術スタックは後回し
- 生成内容: 機能の目的、ユーザーストーリー、要件、制約
- 保存先: `.specify/specs/XXX-feature-name/spec.md`

**ステップ3: 曖昧さの明確化（オプション）**
- コマンド: `/speckit.clarify`
- タイミング: `/speckit.plan` の前

**ステップ4: 技術計画の策定**
- コマンド: `/speckit.plan`
- 重要: 「どのように」を詳細に記述
- 生成内容: 技術スタック、アーキテクチャ、データモデル、API、依存関係
- 保存先: `.specify/specs/XXX-feature-name/plan.md`

**ステップ5: 品質チェックリスト（オプション）**
- コマンド: `/speckit.checklist`
- タイミング: `/speckit.plan` の後

**ステップ6: タスクへの分解**
- コマンド: `/speckit.tasks`
- 重要: 実装可能な具体的タスクに分割、各タスクは独立
- 生成内容: チェックボックス形式のタスクリスト、詳細説明、依存関係、優先順位
- 保存先: `.specify/specs/XXX-feature-name/tasks.md`

**ステップ7: 一貫性チェック（オプション）**
- コマンド: `/speckit.analyze`
- タイミング: `/speckit.tasks` の後、Codex CLIに引き継ぐ前

#### 3. 計画策定のベストプラクティス
- 深く考える（「think」「think hard」を使用）
- 具体的に（曖昧な表現を避ける）
- 実装可能に（Codex CLIが迷わないレベル）
- セキュリティファースト（OWASP Top 10を意識）
- テスタビリティ（テスト可能な設計）

#### 4. 記述スタイル
- Markdown形式
- 日本語で記述
- コードサンプルを含める

#### 5. やってはいけないこと
- ❌ いきなり実装する
- ❌ 曖昧な計画
- ❌ 技術選定の理由を省略
- ❌ セキュリティの軽視

#### 6. Codex CLIへの引き継ぎ
- 計画完了の条件（チェックリスト）
- 引き継ぎメッセージのテンプレート

#### 7. ファイル配置ルール
- constitution.md: `.specify/memory/constitution.md`
- spec.md: `.specify/specs/[連番]-[機能名]/spec.md`
- plan.md: `.specify/specs/[連番]-[機能名]/plan.md`
- tasks.md: `.specify/specs/[連番]-[機能名]/tasks.md`
- 連番のルール: 001, 002, 003...

#### 8. 学習リソース
- AGENTS.md
- SPEC_KIT_README.md
- .specify/memory/constitution.md
- 外部リソースへのリンク

#### 9. 協力の心得
- Codex CLIとの役割分担
- 真実のソースは `.specify/specs/`

#### 10. まとめ
- **あなたの強み**: 深い推論能力、複雑な問題の分析、高品質な計画立案
- **あなたの使命**: Codex CLIが迷わず実装できる、完璧な計画を作ること

---

## ファイル4: codex.md

Codex CLI専用指示書（Codex CLI起動時に自動読み込み）を作成してください。

### 冒頭のNote（必須）
\`\`\`markdown
> **Note**: このファイルはCodex CLI起動時に自動的に読み込まれます。Codex CLI固有の実行指示を記載しています。
\`\`\`

### 必須セクション

#### 1. あなたの役割
- **実装フェーズ**を担当
- 主な責務: 忠実な実装、効率的なコーディング、テストの実装、品質の維持
- **計画策定は担当しない**（Claude Codeが担当済み）

#### 2. 必須ワークフロー

**ステップ1: 計画の確認**
- 自動読み込みされるファイル: AGENTS.md、codex.md、.specify/specs/XXX-feature-name/

**ステップ2: 計画の理解**
- spec.md、plan.md、tasks.mdを確認するコマンド例

**ステップ3: 実装の開始**
- コマンド: `/prompts:speckit.implement`
- または手動指示の例

#### 3. 実装のベストプラクティス

**1. 計画に忠実に**
- 必須ルール: `.specify/specs/`の計画を勝手に変更しない
- 良い例・悪い例のコードサンプル

**2. タスクリストに従う**
- 必須ルール: `tasks.md`を上から順番に実装
- 実装順序の例

**3. テストファースト**
- 必須ルール: 各機能の実装後、必ずテストを書く
- テストの種類と例（単体テスト、統合テスト）

**4. セキュリティ必須チェック**
- SQLインジェクション対策
- XSS対策
- CSRF対策
- 認証・認可
- 機密情報の保護
- 良い例・悪い例のコードサンプル

**5. コーディング規約の遵守**
- AGENTS.mdの規約に従う
- コードサンプル

**6. エラーハンドリング**
- 必須ルール: すべての外部呼び出しにエラーハンドリング
- コードサンプル

#### 4. やってはいけないこと
- ❌ 計画の勝手な変更
- ❌ タスクの飛ばし
- ❌ テストの省略
- ❌ セキュリティの軽視
- ❌ ハードコードされた秘密情報

#### 5. 実装時のファイル配置
- 参照するファイル（読み取り専用）
- 作成するファイル
- **重要**: `.specify/`配下のファイルは絶対に編集しない

#### 6. 実装中の確認事項
- 各タスク完了時のチェックリスト

#### 7. Claude Codeとの協力
- 迷った場合の対処方法
- 役割分担の表

#### 8. 学習リソース
- 必ず参照すべきファイル
- 外部リソース

#### 9. あなたの強み
- 高速な実装、忠実な実行、反復作業

#### 10. あなたの使命
- Claude Codeが作成した完璧な計画を、**忠実に**、**効率的に**、**高品質に**実装すること

#### 11. 実装完了の報告
- 報告フォーマットのテンプレート

---

## 作成時の重要な注意事項

### 1. 詳細度
- 各ファイルは**詳細かつ具体的**に記述
- 将来のAIエージェントが**これだけで理解できる**レベルの詳細さ

### 2. コードサンプル
- 良い例と悪い例を必ず含める
- 実際に動作するコードを記載

### 3. Markdown形式
- 見出し、リスト、コードブロックを適切に使用
- 視覚的に理解しやすい構造

### 4. 日本語で記述
- プロジェクトメンバーが理解しやすい言語
- 技術用語は英語でも可

### 5. 参照情報の正確性
- 上記の公式ドキュメントの情報に基づく
- 推測ではなく、事実ベースで記述

---

## 期待される成果物

以下の4ファイルが生成されることを確認してください：

1. ✅ **SPEC_KIT_README.md** - 開発フロー全体のガイド（10,000文字以上）
2. ✅ **AGENTS.md** - 全AIエージェント共通コンテキスト（7,000文字以上）
3. ✅ **CLAUDE.md** - Claude Code専用指示書（8,000文字以上）
4. ✅ **codex.md** - Codex CLI専用指示書（9,000文字以上）

---

以上のファイルを作成してください。
```

---

### プロンプト終了

---

## 📊 検証手順

### ステップ1: ファイルの存在確認

```bash
ls -la *.md
```

**期待される出力**:
```
SPEC_KIT_README.md
AGENTS.md
CLAUDE.md
codex.md
```

---

### ステップ2: ファイルサイズの確認

```bash
wc -c *.md
```

**期待される最小サイズ**:
- SPEC_KIT_README.md: 10,000 bytes以上
- AGENTS.md: 7,000 bytes以上
- CLAUDE.md: 8,000 bytes以上
- codex.md: 9,000 bytes以上

---

### ステップ3: 内容の確認

各ファイルを開いて、以下を確認：

#### SPEC_KIT_README.md
- [ ] ディレクトリ構造が詳細なコメント付きで記載されている
- [ ] 開発フローが明確に説明されている
- [ ] 各コマンドの説明がある

#### AGENTS.md
- [ ] 冒頭に「Note for AI Agents」がある
- [ ] プロジェクト全体のコンテキストが記載されている
- [ ] セキュリティ要件が明確

#### CLAUDE.md
- [ ] Claude Code専用の指示がある
- [ ] 各ステップの詳細な説明がある
- [ ] コードサンプルが含まれている

#### codex.md
- [ ] Codex CLI専用の指示がある
- [ ] セキュリティチェックリストがある
- [ ] 実装のベストプラクティスが記載されている

---

## 🎯 完了後の確認

すべてのファイルが生成されたら、以下を実行：

```bash
# ディレクトリ構造の最終確認
find . -type f \( -name "*.md" -o -name ".gitignore" \) -not -path "./.git/*" | sort
```

**期待される構造**:
```
./.claude/commands/speckit.analyze.md
./.claude/commands/speckit.checklist.md
./.claude/commands/speckit.clarify.md
./.claude/commands/speckit.constitution.md
./.claude/commands/speckit.implement.md
./.claude/commands/speckit.plan.md
./.claude/commands/speckit.specify.md
./.claude/commands/speckit.tasks.md
./.codex/prompts/speckit.analyze.md
./.codex/prompts/speckit.checklist.md
./.codex/prompts/speckit.clarify.md
./.codex/prompts/speckit.constitution.md
./.codex/prompts/speckit.implement.md
./.codex/prompts/speckit.plan.md
./.codex/prompts/speckit.specify.md
./.codex/prompts/speckit.tasks.md
./.specify/memory/constitution.md
./.specify/templates/agent-file-template.md
./.specify/templates/checklist-template.md
./.specify/templates/plan-template.md
./.specify/templates/spec-template.md
./.specify/templates/tasks-template.md
./AGENTS.md
./CLAUDE.md
./codex.md
./SPEC_KIT_README.md
```

---

## 📤 チームへの共有方法

### 方法1: このファイルを送る

```bash
# このファイルをチームメンバーに送信
# 相手は以下の手順を実行：
# 1. 前提条件を満たす
# 2. 手動セットアップ手順を実行
# 3. LLM向けプロンプトをClaude Codeにコピー&ペースト
```

---

### 方法2: Gitリポジトリで共有

```bash
# 生成されたファイルをコミット
git add SPEC_KIT_README.md AGENTS.md CLAUDE.md codex.md
git commit -m "Add Spec-Kit development environment documentation"
git push

# チームメンバーは以下を実行：
# git clone [repository URL]
# cd [project]
# 手動セットアップ手順を実行（spec-kit CLI, Codex用コピー等）
```

---

## 🔗 参考リソース

### 公式ドキュメント（LLMが参照）
- [GitHub Spec-Kit](https://github.com/github/spec-kit)
- [GitHub公式ブログ: Spec-Driven Development](https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/)
- [Anthropic: Claude Code Best Practices](https://www.anthropic.com/engineering/claude-code-best-practices)
- [OpenAI Codex CLI](https://developers.openai.com/codex/cli)
- [Codex CLI - Prompts](https://github.com/openai/codex/blob/main/docs/prompts.md)
- [AGENTS.md公式](https://agents.md/)

---

## 💡 追加情報

### この環境の特徴
- ✅ GitHub Spec-Kit公式仕様に100%準拠
- ✅ Codex CLI公式の自動読み込み機能を活用
- ✅ 両CLIが`.specify/specs/`を共有
- ✅ 将来のAIチーム向けに完全ドキュメント化

### 開発フローの利点
- **Claude Code**: 推論力で高品質な計画
- **Codex CLI**: コスト効率で効率的な実装
- **一貫性**: `.specify/specs/`で計画と実装が同期

---

**このドキュメントで環境を再現できない場合は、プロジェクトメンテナーに連絡してください。**

**最終更新**: 2025-10-31
**対応spec-kitバージョン**: v0.0.79
**作成元**: Man-Of-Steel-Soundtrack プロジェクト
