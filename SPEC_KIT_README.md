# Spec-Kit開発環境ガイド

## 📋 プロジェクト概要

このプロジェクトは**Spec-Driven Development (SDD)**を採用しています。
GitHubの公式spec-kitツールキットを使用し、以下のワークフローで開発を進めます：

**Claude Code（計画策定）→ Codex CLI（実装実行）**

---

## 🎯 開発フロー

### **フェーズ1: Claude Codeで計画策定**

Claude Codeの推論力を活用して高品質な計画を立案します。

```bash
# Claude Code起動
claude

# 1. プロジェクト原則を確立
/speckit.constitution
# → .specify/memory/constitution.md に保存
# → プロジェクトの品質基準、セキュリティ要件、テスト戦略を定義

# 2. 機能仕様を作成
/speckit.specify
# → .specify/specs/XXX-feature-name/spec.md に保存
# → 「何を」「なぜ」を詳細に記述（技術スタックは後回し）

# 3. 技術計画を策定
/speckit.plan
# → .specify/specs/XXX-feature-name/plan.md に保存
# → 技術スタック、アーキテクチャ、制約条件を定義

# 4. タスクに分解
/speckit.tasks
# → .specify/specs/XXX-feature-name/tasks.md に保存
# → 実装可能な具体的タスクリストを生成
```

---

### **フェーズ2: Codex CLIで実装実行**

Codex CLIのコスト効率を活用して計画を忠実に実装します。

```bash
# Codex CLI起動
codex

# Codexは以下を自動的に読み込む：
# - AGENTS.md（プロジェクト全体のコンテキスト）
# - codex.md（Codex専用の指示）
# - .specify/specs/XXX-feature-name/以下の全ファイル

# 実装実行
/prompts:speckit.implement

# または手動で指示
@.specify/specs/001-feature-name/tasks.md このタスクリストに従って実装してください
```

---

### **オプションコマンド**

品質向上のための追加コマンド：

- `/speckit.clarify` - 曖昧な要件を明確化（/speckit.plan の前に実行）
- `/speckit.analyze` - 成果物の一貫性チェック（/speckit.tasks の後に実行）
- `/speckit.checklist` - 品質チェックリスト生成（/speckit.plan の後に実行）

---

## 📁 ディレクトリ構造

```
Man-Of-Steel-Soundtrack/
│
├── SPEC_KIT_README.md           # 本ファイル - 開発フロー全体のガイド
├── AGENTS.md                    # 全AIエージェント共通のプロジェクトコンテキスト
├── CLAUDE.md                    # Claude Code専用の実行指示
├── codex.md                     # Codex CLI専用の実行指示
│
├── .git/                        # Gitリポジトリ
├── .gitignore                   # Git除外設定（.claude/の認証情報を保護）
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
    │       ├── research.md      # 技術調査メモ（Phase 0）
    │       ├── data-model.md    # データモデル定義（Phase 1）
    │       ├── quickstart.md    # クイックスタートガイド（Phase 1）
    │       └── contracts/       # APIコントラクト定義（Phase 1）
    │
    ├── templates/               # 各種ドキュメントテンプレート
    │   ├── spec-template.md     # 仕様書テンプレート
    │   ├── plan-template.md     # 計画書テンプレート
    │   ├── tasks-template.md    # タスクリストテンプレート
    │   ├── checklist-template.md # チェックリストテンプレート
    │   └── agent-file-template.md # エージェントファイルテンプレート
    │
    └── scripts/                 # 自動化スクリプト
        └── bash/                # シェルスクリプト
            ├── check-prerequisites.sh    # 前提条件チェック
            ├── common.sh                 # 共通関数
            ├── create-new-feature.sh     # 新機能作成
            ├── setup-plan.sh             # 計画セットアップ
            └── update-claude-md.sh       # CLAUDE.md更新
```

---

## 🔑 重要ファイルの役割

### **AGENTS.md**
- **目的**: 全AIエージェントが自動的に読み込む共通コンテキスト
- **内容**: プロジェクト概要、アーキテクチャ方針、コーディング規約、テスト要件
- **読み込み**: Claude Code、Codex CLI、Gemini CLI等が起動時に自動認識

### **CLAUDE.md**
- **目的**: Claude Code専用の実行指示
- **内容**: 詳細な推論と計画立案に関する指示
- **読み込み**: Claude Code起動時に自動認識

### **codex.md**
- **目的**: Codex CLI専用の実行指示
- **内容**: .specify/specs/の計画を忠実に実装する指示
- **読み込み**: Codex CLI起動時に自動認識

### **.specify/memory/constitution.md**
- **目的**: プロジェクトの憲法（不変の原則）
- **内容**: 品質基準、セキュリティ要件、テスト戦略、開発哲学
- **生成**: `/speckit.constitution` コマンドで作成

### **.specify/specs/XXX-feature-name/**
- **目的**: 各機能の完全な仕様・計画・タスク
- **重要性**: これが「真実のソース」- Claude Codeが生成、Codex CLIが参照
- **内容**:
  - `spec.md`: 機能の「何を」「なぜ」を記述
  - `plan.md`: 技術的な「どのように」を記述
  - `tasks.md`: 実装可能な具体的タスクリスト

---

## 🔄 ファイルフローの仕組み

```
Claude Code                      Codex CLI
    │                               │
    ├─ /speckit.specify             │
    │   └→ .specify/specs/001-feature/spec.md
    │                               │
    ├─ /speckit.plan                │
    │   └→ .specify/specs/001-feature/plan.md
    │                               │
    ├─ /speckit.tasks               │
    │   └→ .specify/specs/001-feature/tasks.md
    │                               │
    │                               ├─ 起動時に自動読み込み:
    │                               │   ├─ AGENTS.md
    │                               │   ├─ codex.md
    │                               │   └─ .specify/specs/001-feature/*
    │                               │
    │                               ├─ /prompts:speckit.implement
    │                               │   └→ コードを実装
    │                               │
```

**ポイント**: `.specify/specs/` ディレクトリが両CLIの橋渡し役

---

## 🚀 セットアップ手順（初回のみ）

```bash
# 1. spec-kit CLIをインストール
uv tool install specify-cli --from git+https://github.com/github/spec-kit.git

# 2. プロジェクトを初期化（既に完了済み）
# specify init . --ai claude

# 3. Codex用コマンドをコピー（既に完了済み）
# mkdir -p .codex/prompts
# cp .claude/commands/speckit.*.md .codex/prompts/

# 4. コンテキストファイルを作成（次のセクション参照）
```

---

## 📝 推奨ワークフロー例

### **新機能開発の場合**

1. **Claude Code起動**
   ```bash
   claude
   ```

2. **憲法を確認（初回のみ）**
   ```
   /speckit.constitution
   ```

3. **仕様を作成**
   ```
   /speckit.specify
   リアルタイムチャット機能をメッセージ履歴とユーザープレゼンス付きで実装
   ```

4. **必要に応じて明確化**
   ```
   /speckit.clarify
   ```

5. **技術計画を策定**
   ```
   /speckit.plan
   WebSocketでリアルタイム通信、PostgreSQLで履歴、Redisでプレゼンス管理
   ```

6. **品質チェック（オプション）**
   ```
   /speckit.checklist
   ```

7. **タスクに分解**
   ```
   /speckit.tasks
   ```

8. **一貫性を確認（オプション）**
   ```
   /speckit.analyze
   ```

9. **Claude Code終了 → Codex CLI起動**
   ```bash
   # Codex起動
   codex
   ```

10. **実装実行**
    ```
    /prompts:speckit.implement
    ```

---

## 🎨 各CLIの強み

### **Claude Code**

**最適用途**: Specify → Plan → Tasks フェーズ

### **Codex CLI**


**最適用途**: Implement フェーズ

---



---

## 🔗 関連リソース

- [GitHub Spec-Kit公式リポジトリ](https://github.com/github/spec-kit)
- [GitHub公式ブログ: Spec-Driven Development](https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/)
- [Anthropic: Claude Code Best Practices](https://www.anthropic.com/engineering/claude-code-best-practices)
- [OpenAI Codex CLI公式ドキュメント](https://developers.openai.com/codex/cli)

---

**最終更新**: 2025-10-31
**Spec-Kit バージョン**: v0.0.79
**構成**: Claude Code (計画) + Codex CLI (実装)
