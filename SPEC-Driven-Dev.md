# Spec-Driven Development ワークフロー（サクヤヒメプロジェクト）

## 🎯 このドキュメントの目的

**【LLM向け重要事項】**

このドキュメントは、AI Code Assistant（Claude Code等）がコンテキストに含めたときに、Spec-Driven Development（SDD）の開発プロセスを正確に理解し、適切な順序で実行できるよう設計されています。

各セクションには以下が明記されています:
- ✅ 実行すべきコマンド
- 📥 期待される入力内容
- 📤 生成されるファイルと内容
- ➡️ 次に実行すべきアクション

---

## 📋 クイックリファレンス（コマンド一覧）

| フェーズ | コマンド | 目的 | 必須/任意 | 実行タイミング |
|---------|---------|------|----------|---------------|
| 0 | `specify init --here --ai claude` | 環境初期化 | ✅ 必須（1回のみ） | プロジェクト開始時 |
| 1 | `/constitution` | プロジェクト原則確立 | ✅ 必須（1回のみ） | 環境初期化直後 |
| 2 | `/specify` | 機能仕様作成 | ✅ 必須 | 新機能開発時 |
| 2.5 | `/clarify` | 仕様明確化 | ⚠️ 推奨 | /specify 直後 |
| 3 | `/plan` | 技術実装計画策定 | ✅ 必須 | /specify 完了後 |
| 4 | `/tasks` | タスク分解 | ✅ 必須 | /plan 完了後 |
| 4.5 | `/analyze` | 整合性分析 | ⚠️ 推奨 | /tasks 直後 |
| 5 | `/implement` | AI支援実装 | ✅ 必須 | /tasks 完了後 |

---

## 🚀 初期セットアップ（1回のみ実行）

### ステップ1: Spec-Kitテンプレート初期化

```bash
cd /Users/knoxv/sakuyahime-ui
uvx --from git+https://github.com/github/spec-kit.git specify init --here --ai claude
```

**生成されるファイル:**
```
.claude/commands/         ← スラッシュコマンド定義
  ├── constitution.md
  ├── specify.md
  ├── plan.md
  ├── tasks.md
  ├── implement.md
  ├── clarify.md
  └── analyze.md
memory/                   ← プロジェクト記憶
  └── constitution.md
scripts/bash/             ← 自動化スクリプト
```

**バージョン記録（追跡用）:**
```bash
echo "Version: v0.0.56" > .spec-kit-version
echo "Initialized: $(date +%Y-%m-%d)" >> .spec-kit-version
git add .claude/ memory/ scripts/ .spec-kit-version
git commit -m "chore: initialize spec-kit v0.0.56"
```

---

## 📖 開発ワークフロー（5段階プロセス）

### Phase 1: `/constitution` - プロジェクト原則確立

#### 🎯 目的
プロジェクト全体の開発方針・制約・品質基準を確立

#### ⏰ 実行タイミング
- プロジェクト開始時（1回のみ）
- 大幅な方針変更時（稀）

#### ✅ 実行コマンド
```
/constitution サクヤヒメのプロジェクト原則を確立したい。以下を遵守:
- モバイルファーストUI必須
- TypeScript strict mode必須
- テストファースト開発（TDD）
- アクセシビリティ最優先
- パフォーマンス: LCP < 2.5s
- Tailwind CSS v4 使用必須
- Next.js 14 App Router必須
```

#### 📤 生成されるファイル
- `memory/constitution.md` - プロジェクト憲法

#### 期待される内容
- コア原則（5-9項目）
- 技術スタック制約
- 品質基準
- 開発プロセス
- ガバナンス

#### ➡️ 次のアクション
✅ `memory/constitution.md` を確認
✅ チーム全体で合意
→ Phase 2へ進む

---

### Phase 2: `/specify` - 機能仕様作成

#### 🎯 目的
新機能の「WHAT」と「WHY」を明確化（HOWは記述しない）

#### ⏰ 実行タイミング
- 新機能開発開始時
- 既存機能の大幅改修時

#### ✅ 実行コマンド例
```
/specify ケアギバー検索にフィルター機能を追加。
地域（都道府県・市区町村）、資格種別（複数選択可）、料金帯（スライダー形式）で絞り込み。
検索結果は関連度順でソート。フィルター条件は保存可能。
```

#### 📥 入力内容の指針
- ✅ ユーザーシナリオ
- ✅ 達成したいビジネス目標
- ✅ 制約条件
- ❌ 技術実装詳細（この段階では不要）
- ❌ コンポーネント名やAPI設計（/planで決定）

#### 📤 生成されるファイル
- `memory/specs/{feature-name}.md` - 機能仕様書
- Gitブランチ: `feat/{feature-name}`

#### 期待される内容
```markdown
# 機能仕様: ケアギバー検索フィルター

## ユーザーシナリオ
1. 母親ユーザーが地域絞り込みで近隣ケアギバーを検索
2. 複数の資格条件で専門性の高いケアギバーを発見
3. 予算に応じた料金帯でフィルタリング

## 機能要件
FR-001: 地域選択は都道府県→市区町村の2段階
FR-002: 資格は複数選択可能（チェックボックス）
FR-003: 料金帯は¥1,000-¥10,000の範囲でスライダー
FR-004: フィルター条件はローカルストレージに保存
FR-005: 検索結果は関連度順にソート

## [NEEDS CLARIFICATION]
- 検索結果0件時の代替案表示は必要か？
```

#### ➡️ 次のアクション
✅ `memory/specs/{feature-name}.md` を確認
✅ `[NEEDS CLARIFICATION]` マーカーがあるか確認
→ ある場合: Phase 2.5 `/clarify`
→ ない場合: Phase 3 `/plan`

---

### Phase 2.5: `/clarify` - 仕様明確化（オプション・推奨）

#### 🎯 目的
`[NEEDS CLARIFICATION]`で示された曖昧性を解消

#### ⏰ 実行タイミング
- `/specify`直後
- `spec.md`に`[NEEDS CLARIFICATION]`がある場合

#### ✅ 実行コマンド
```
/clarify
```

#### 動作
1. 最大5つの質問を提示
2. ユーザーが回答
3. `spec.md`を自動更新
4. 曖昧性なし→自動完了

#### 📤 更新されるファイル
- `memory/specs/{feature-name}.md` - 明確化済み仕様

#### ➡️ 次のアクション
✅ すべての`[NEEDS CLARIFICATION]`が解消されたか確認
→ Phase 3 `/plan`

---

### Phase 3: `/plan` - 技術実装計画策定

#### 🎯 目的
仕様を「HOW」に変換（技術スタック・アーキテクチャ・API設計）

#### ⏰ 実行タイミング
- `/specify`（または`/clarify`）完了後

#### ✅ 実行コマンド
```
/plan
```

#### 📥 AIが自動的に考慮する内容
- `memory/constitution.md`の制約
- 既存のプロジェクト構造（`app/`, `components/`）
- `CLAUDE.md`のアーキテクチャパターン
- 現在の技術スタック

#### 📤 生成されるファイル
- `memory/plans/{feature-name}.md` - 技術実装計画

#### 期待される内容
```markdown
# 実装計画: ケアギバー検索フィルター

## 技術スタック
- Next.js Server Components（フィルター状態管理）
- Zustand（クライアント状態）
- Tailwind CSS v4（UI）
- React Hook Form（フォーム）

## コンポーネント設計
### 新規作成
- `components/caregiver-filter.tsx` - フィルターUI
- `components/ui/range-slider.tsx` - 料金スライダー

### 修正
- `app/home/page.tsx` - フィルター統合

## API設計
GET /api/caregivers?region=tokyo&licenses=nurse,midwife&priceMin=1000&priceMax=5000

## データフロー
1. ユーザーがフィルター変更
2. Zustandストア更新
3. API呼び出し（debounce 300ms）
4. 検索結果更新
5. localStorage保存

## テスト戦略
- Unit: フィルターロジック
- Integration: API + フィルター連携
- E2E: ユーザーフロー全体
```

#### ➡️ 次のアクション
✅ `memory/plans/{feature-name}.md` を確認
✅ `memory/constitution.md`との整合性確認
→ Phase 4 `/tasks`

---

### Phase 4: `/tasks` - 実行可能タスク分解

#### 🎯 目的
実装計画を実行可能なタスクに分解（TDD順序）

#### ⏰ 実行タイミング
- `/plan`完了後

#### ✅ 実行コマンド
```
/tasks
```

#### 📥 AIが自動的に考慮する内容
- `memory/plans/{feature-name}.md`の実装計画
- TDD原則（テストファースト）
- タスク依存関係
- 並列実行可能性

#### 📤 生成されるファイル
- `memory/tasks/{feature-name}.md` - タスクリスト

#### 期待される内容
```markdown
# タスク: ケアギバー検索フィルター

## Setup
- [P] T001: Zustand store作成（types定義）
- [P] T002: API route作成（/api/caregivers）

## Tests First (TDD)
- T003: フィルターロジックのunit test作成
- T004: API integration test作成
- [P] T005: range-sliderコンポーネントtest作成
- [P] T006: caregiver-filterコンポーネントtest作成

## Core Implementation
- T007: Zustand store実装（T003のテストに合格）
- T008: API route実装（T004のテストに合格）
- T009: range-sliderコンポーネント実装（T005合格）
- T010: caregiver-filterコンポーネント実装（T006合格）

## Integration
- T011: app/home/page.tsxにフィルター統合
- T012: localStorage保存機能実装
- T013: E2Eテスト作成・実行

## Polish
- T014: アクセシビリティ検証（ARIA属性）
- T015: パフォーマンス最適化（debounce確認）
- T016: ドキュメント更新（CLAUDE.md）

[P] = 並列実行可能
```

#### ➡️ 次のアクション
✅ `memory/tasks/{feature-name}.md` を確認
✅ タスク順序の妥当性確認
→ Phase 4.5 `/analyze`（推奨）

---

### Phase 4.5: `/analyze` - 整合性分析（推奨）

#### 🎯 目的
spec/plan/tasksの整合性チェック（実装前の品質ゲート）

#### ⏰ 実行タイミング
- `/tasks`直後（必ず実装前に実行）

#### ✅ 実行コマンド
```
/analyze
```

#### 動作
1. `spec.md`, `plan.md`, `tasks.md`を読み込み
2. 以下を検出:
   - 重複タスク
   - 仕様の未カバレッジ
   - 憲法違反
   - 不整合
   - 曖昧性

#### 📤 生成されるファイル
- Markdownレポート（ターミナル出力）

#### 期待される出力
```markdown
# 分析レポート: ケアギバー検索フィルター

## ✅ 整合性: 良好
- spec.mdのすべての要件がtasksでカバー済み
- constitution.mdの制約に準拠

## ⚠️ 発見事項（2件）

### 1. 未カバレッジ: エラーハンドリング
- spec.md FR-007「API失敗時のフォールバック」
- tasks.mdに該当タスクなし
- 推奨: T013とT014の間にタスク追加

### 2. 曖昧性: ローカルストレージキー名
- plan.mdで未定義
- 推奨: 明示的に指定

## 推奨アクション
1. `/tasks`を再実行してエラーハンドリングタスク追加
2. `/plan`でlocalStorageキー名を明記
```

#### ➡️ 次のアクション
- ✅ 問題なし → Phase 5 `/implement`
- ⚠️ 問題あり → 該当フェーズに戻って修正 → `/analyze`再実行

---

### Phase 5: `/implement` - AI支援実装

#### 🎯 目的
タスクリストを順次実行（TDD順序）

#### ⏰ 実行タイミング
- `/analyze`で問題なし確認後

#### ✅ 実行コマンド
```
/implement
```

#### 動作
1. `memory/tasks/{feature-name}.md`を読み込み
2. Setup → Tests → Core → Integration → Polish の順で実装
3. 各タスク完了後に`[X]`マーク
4. テスト失敗時は修正後に進行

#### 📤 生成・修正されるファイル
- `components/caregiver-filter.tsx` - 新規作成
- `components/ui/range-slider.tsx` - 新規作成
- `app/home/page.tsx` - 修正
- `__tests__/caregiver-filter.test.tsx` - 新規作成
- etc.

#### 実装中の動作
```markdown
# タスク: ケアギバー検索フィルター

## Setup
- [X] T001: Zustand store作成
- [X] T002: API route作成

## Tests First (TDD)
- [進行中] T003: フィルターロジックのunit test作成
```

#### ➡️ 次のアクション
✅ すべてのタスクが`[X]`完了
✅ `pnpm test`実行して全テスト合格
✅ `pnpm build`実行してビルド成功
✅ `git commit`して機能ブランチにコミット
✅ PRレビュー依頼

---

## 🔧 カスタマイズガイド

### カスタマイズすべきファイル

| ファイル | カスタマイズ推奨度 | 理由 |
|---------|------------------|------|
| `.claude/commands/specify.md` | ⭐⭐⭐ 高 | サクヤヒメ固有の仕様テンプレートに最適化 |
| `.claude/commands/plan.md` | ⭐⭐⭐ 高 | Next.js/Tailwind固有の技術制約を明記 |
| `.claude/commands/constitution.md` | ⭐⭐ 中 | プロジェクト固有の原則追加 |
| `.claude/commands/tasks.md` | ⭐⭐ 中 | TDD順序の詳細化 |
| `memory/constitution.md` | ⭐⭐⭐ 高 | サクヤヒメの品質基準・制約を記載 |

### カスタマイズ例: `.claude/commands/specify.md`

```markdown
# 追加セクション: サクヤヒメ固有チェックリスト

## モバイルUX要件（必須）
- [ ] タッチターゲットサイズ: 最小44x44px
- [ ] スワイプジェスチャー対応
- [ ] オフライン時の挙動定義

## アクセシビリティ要件（必須）
- [ ] ARIA属性適切に設定
- [ ] キーボードナビゲーション可能
- [ ] スクリーンリーダー対応

## パフォーマンス要件（必須）
- [ ] LCP < 2.5s
- [ ] FID < 100ms
- [ ] CLS < 0.1
```

---

## 🏥 サクヤヒメプロジェクト固有設定

### プロジェクト制約（必ず遵守）

```markdown
# サクヤヒメ開発憲法

## 技術スタック（固定）
- Next.js 14 App Router
- TypeScript（strict mode）
- Tailwind CSS v4
- pnpm

## UI/UXプリンシパル
1. モバイルファースト（768px breakpoint）
2. 日本語UI専用
3. アクセシビリティ最優先

## パフォーマンス基準
- LCP < 2.5s
- FID < 100ms
- CLS < 0.1

## テスト要件
- カバレッジ: 80%以上
- E2Eテスト: 全ユーザーフロー

## コード品質
- ESLint: ビルド時エラー無視（警告のみ）
- TypeScript: strict mode必須
```

### ディレクトリ構造制約

```
app/                    # Next.js App Router（変更不可）
components/             # 再利用コンポーネント
  ├── ui/              # Shadcn/ui基盤
  ├── [認証系]
  ├── [ホーム系]
  └── [メッセージ系]
lib/                   # ユーティリティ
  ├── config.ts        # アプリ設定
  ├── types.ts         # 共通型定義
  └── utils.ts         # コアユーティリティ
```

---

## 🚨 トラブルシューティング

### 問題1: `/specify`がコマンドとして認識されない

**原因:** `.claude/commands/specify.md`が存在しない

**解決策:**
```bash
ls -la .claude/commands/
# ファイルがない場合:
uvx --from git+https://github.com/github/spec-kit.git specify init --here --ai claude --force
```

---

### 問題2: `/plan`が既存のアーキテクチャを無視する

**原因:** `CLAUDE.md`の情報が不十分

**解決策:**
1. `CLAUDE.md`のファイル構造セクションを充実
2. `/plan`実行時に明示的に指示:
```
/plan 必ず既存のCLAUDE.mdのアーキテクチャパターンに従うこと
```

---

### 問題3: `/tasks`で並列実行タスクが少ない

**原因:** `.claude/commands/tasks.md`のパラメータ調整不足

**解決策:**
`.claude/commands/tasks.md`に以下を追加:
```markdown
## 並列実行判定ルール
- 異なるファイルへの操作は並列実行可能に`[P]`マーク
- 同一ファイルでもテスト/実装が独立なら並列可能
```

---

## 📚 テンプレート更新ポリシー

### 基本方針
- **初回のみ`specify init`実行**
- **以降は独自カスタマイズを優先**
- **Spec-Kit本体の更新は任意追従**

### 更新確認方法
```bash
# GitHub Releasesを確認
curl -s https://api.github.com/repos/github/spec-kit/releases/latest | grep tag_name

# 現在のバージョン確認
cat .spec-kit-version
```

### 更新が必要な場合
1. セキュリティ修正
2. 重大なバグ修正
3. 使いたい新機能追加

**更新手順:**
```bash
# 1. 一時ディレクトリで最新版取得
cd /tmp
uvx --from git+https://github.com/github/spec-kit.git specify init spec-kit-latest --ai claude

# 2. 差分確認
diff -r /tmp/spec-kit-latest/.claude/ /Users/knoxv/sakuyahime-ui/.claude/

# 3. 必要な変更のみ手動マージ
code --diff /tmp/spec-kit-latest/.claude/commands/specify.md \
             /Users/knoxv/sakuyahime-ui/.claude/commands/specify.md

# 4. バージョン更新記録
echo "Updated: $(date +%Y-%m-%d)" >> .spec-kit-version
```

---

## 🔗 参考リンク

- [Spec-Kit公式リポジトリ](https://github.com/github/spec-kit)
- [Spec-Driven Development解説](https://github.com/github/spec-kit/blob/main/spec-driven.md)
- [Claude Codeドキュメント](https://docs.claude.com/en/docs/claude-code)
- [サクヤヒメプロジェクトドキュメント](./CLAUDE.md)

---

## ✅ チェックリスト: 新機能開発フロー

```
新機能開発時のチェックリスト:

Phase 0: 準備
□ 最新のmainブランチをpull
□ `pnpm install`で依存関係更新

Phase 1: 憲法確認
□ `memory/constitution.md`を読んで制約確認

Phase 2: 仕様作成
□ `/specify [機能説明]`実行
□ `memory/specs/{feature}.md`生成確認
□ `[NEEDS CLARIFICATION]`の有無確認

Phase 2.5: 明確化（必要時）
□ `/clarify`実行
□ 質問に回答
□ `spec.md`更新確認

Phase 3: 実装計画
□ `/plan`実行
□ `memory/plans/{feature}.md`確認
□ 技術スタックが`constitution.md`に準拠しているか確認

Phase 4: タスク分解
□ `/tasks`実行
□ `memory/tasks/{feature}.md`確認
□ TDD順序（Tests → Implementation）確認

Phase 4.5: 整合性チェック
□ `/analyze`実行
□ 問題なし確認（または修正後に再実行）

Phase 5: 実装
□ `/implement`実行
□ すべてのタスクが`[X]`完了
□ `pnpm test`全テスト合格
□ `pnpm build`ビルド成功
□ `pnpm lint`警告確認

Phase 6: レビュー
□ `git commit`
□ PRレビュー依頼
□ メインブランチへマージ
```

---

## 📝 LLM向け補足情報

### このドキュメントを読むAIへの指示

1. **段階的実行を厳守**
   - Phase 1 → 2 → 3 → 4 → 5の順序は変更不可
   - 各フェーズ完了まで次へ進まない

2. **ファイルパスは絶対パス優先**
   - `/Users/knoxv/sakuyahime-ui/`を基準
   - 相対パスは使用しない

3. **カスタマイズを優先**
   - `.claude/commands/`のテンプレートを読み込む
   - デフォルト動作よりプロジェクト固有設定を優先

4. **チェックリストを活用**
   - 各Phase終了時にチェックリスト項目を確認
   - 未完了項目があれば進まない

5. **constitution.mdは絶対遵守**
   - すべての決定は`memory/constitution.md`に準拠
   - 矛盾する場合は必ずユーザーに確認

---

**最終更新:** 2025-10-06
**Spec-Kit Version:** v0.0.56
**プロジェクト:** サクヤヒメ（子育て支援マッチングアプリ）
