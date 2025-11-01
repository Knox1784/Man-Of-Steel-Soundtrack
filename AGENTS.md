# Man-Of-Steel-Soundtrack Project

> **Note for AI Agents**: このファイルは全AIエージェント（Claude Code、Codex CLI、Gemini CLI等）が起動時に自動的に読み込む共通コンテキストです。プロジェクト全体の方針、アーキテクチャ、規約を記載しています。

---

## 🎯 プロジェクト概要

### プロジェクト名
Man-Of-Steel-Soundtrack

### 目的
[ここにプロジェクトの目的を記載]

### 開発体制
- **計画フェーズ**: Claude Code（推論・計画立案）
- **実装フェーズ**: Codex CLI（効率的な実装）

---

## 🏗️ アーキテクチャ方針

### 技術スタック
- **言語**: [使用言語を記載]
- **フレームワーク**: [使用フレームワークを記載]
- **データベース**: [使用DBを記載]
- **インフラ**: [デプロイ環境を記載]

### 設計原則
1. **シンプルさ**: 複雑さを避け、理解しやすいコードを書く
2. **モジュール性**: 機能を小さく分割し、再利用可能にする
3. **テスタビリティ**: すべてのコンポーネントはテスト可能であること
4. **セキュリティファースト**: セキュリティを最優先に考慮する

### ディレクトリ構造
```
Man-Of-Steel-Soundtrack/
├── .specify/specs/     # 全機能の仕様・計画・タスク（真実のソース）
├── .claude/commands/   # Claude Codeスラッシュコマンド
├── .codex/prompts/     # Codex CLIカスタムプロンプト
└── [アプリケーションコード]
```


---

## 🔄 開発ワークフロー

### Spec-Driven Development

このプロジェクトは**仕様駆動開発**を採用しています。

#### フェーズ1: 計画（Claude Code）
```
1. /speckit.constitution - プロジェクト原則確立
2. /speckit.specify      - 機能仕様作成
3. /speckit.plan         - 技術計画策定
4. /speckit.tasks        - タスク分解
```

#### フェーズ2: 実装（Codex CLI）
```
5. /prompts:speckit.implement - 計画に基づいて実装
```

#### 重要なルール
- **計画なしに実装しない**: 必ず `.specify/specs/` に仕様・計画・タスクを作成してから実装
- **計画の更新**: 実装中に仕様変更が必要な場合は、計画を更新してから進める
- **ドキュメントと実装の同期**: 常に一致させる

---

## 📂 ファイル配置ルール

### 仕様・計画・タスク
- **配置場所**: `.specify/specs/XXX-feature-name/`
- **ファイル**:
  - `spec.md` - 機能仕様書
  - `plan.md` - 技術計画書
  - `tasks.md` - タスクリスト
  - `research.md` - 技術調査メモ
  - `data-model.md` - データモデル定義

### 実装コード
- [プロジェクト固有のディレクトリ構造を記載]

### テストコード
- [テストファイルの配置ルールを記載]

---

## 📚 ドキュメント

### 必須ドキュメント
- **SPEC_KIT_README.md**: Spec-Kit開発環境ガイド（本プロジェクト固有）
- **AGENTS.md**: 本ファイル（全AIエージェント共通コンテキスト）
- **CLAUDE.md**: Claude Code専用指示
- **codex.md**: Codex CLI専用指示

### 機能ごとのドキュメント
- `.specify/specs/XXX-feature-name/` 以下に格納

---

## 📞 リソース

### 内部ドキュメント
- [プロジェクト固有のドキュメントリンク]

### 外部リソース
- [GitHub Spec-Kit](https://github.com/github/spec-kit)
- [Claude Code Best Practices](https://www.anthropic.com/engineering/claude-code-best-practices)
- [OpenAI Codex CLI](https://developers.openai.com/codex/cli)

---

**このファイルの役割**: 全AIエージェントがプロジェクトの文脈を理解するための共通知識ベース。起動時に自動的に読み込まれ、開発方針の一貫性を保証します。

**最終更新**: 2025-10-31
