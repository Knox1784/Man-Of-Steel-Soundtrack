# CONTEXT.md - コンテキスト限界対策

> **目的**: Claude Codeのコンテキストウィンドウ限界時も核心情報を維持し、目的・記憶喪失を防止

---

## ① Philosophy アイ

**トニー1人がAI軍団の思想者・指揮者として1億ユーザーのアイシステムを統括**

### LLM理解のための詳細
- **核心アイデンティティ**: このプロジェクトの存在理由そのもの
- **判断基準**: 全ての技術選択・設計判断はこの公理に基づく
- **スケール前提**: 1億ユーザーという前提が全アーキテクチャに影響
- **指揮系統**: トニーが戦略・設計決定、AI軍団が戦術・実装担当
- **プロジェクト名**: 「アイ」= AI妊活支援SaaS、生物学的時間制約と戦う女性のためのシステム

---

## ② Current Milestone & Task

### 今取り組んでいるイシュー番号 / タスク名
- **完了**: 基本的な会話ループ構造実装 → セッション継続性実現
- **完了**: PGvector/Embedding設計実装 → セマンティック検索基盤構築
- **完了**: Stripeサブスクリプション管理機能実装 → キャンセル・ライフサイクル管理
- **完了**: Stripe Webhook完全自動化 → DB自動同期・エラー修正完了
- **完了**: Stripe Webhook 401エラー解決 → SDK実装・署名検証方式改善（2025/01/20）
- **完了**: Supabase GitHub統合準備 → config.tomlへのremotes設定追加（2025/07/25）
- **完了**: Dashboard管理からCLI管理への移行 → マイグレーション履歴整備・全環境統一（2025/08/01）
- **完了**: 短期記憶最適化実装 → Together AI公式マルチターンパターン準拠・時間制限撤廃（2025/08/04）
- **完了**: In-Context Learning統合プロンプト実装 → ReActフォーマット・Chain of Thought・Few-Shot例（2025/08/05）
- **完了**: ステートレスLLM設計コメント追加 → Function Calling情報の永続化設計明確化（2025/08/05）
- **完了**: GitHub Actions CI/CD設定 → ステージング/本番環境への自動デプロイ基盤構築（2025/08/06）
- **完了**: GitHub Actions最終修正 → Environment Secrets設定・config.toml remotes無効化・ワークフロー簡素化（2025/08/06）
- **完了**: Supabase開発ワークフロー自動化 → Migration・Edge Functions・Seedデータ適用の繰り返し作業を完全自動化（2025/08/28）
  - **deploy-migration.sh**: 環境選択・安全確認付きマイグレーション自動適用
  - **deploy-functions.sh**: Edge Functions番号選択式一括デプロイ
  - **seed-test-data.sh**: AIテストシナリオ自動適用（ローカル/ステージング対応）
  - **Seedデータ分割**: 1211行のmonolithicファイルを3つのAIテストシナリオに分割
    - 01-mature-user-6cycles.sql: 成熟ユーザー（高精度予測検証用）
    - 02-cold-start-user.sql: 新規ユーザー（コールドスタート問題検証用）
    - 03-warming-up-user.sql: データ蓄積中ユーザー（学習曲線検証用）
  - **効率化効果**: 手動20分→スクリプト2分、typoエラー撲滅、環境間違い防止
- **完了**: AI内部思考露出問題の解決 → Together AI公式準拠二段ゲート実装（2025/08/10）
- **完了**: ストリーミング応答実装 → SSE形式でリアルタイムAI応答表示（2025/08/10）
- **完了**: 時系列データモデル拡張 → fertility_eventsテーブル追加・10種類イベントタイプ実装（2025/08/15）
- **完了**: Frontend UI最適化 → RecordModal1画面化・RecordViewer日記型表示・ライフスタイルデータ対応（2025/08/15）
- **完了**: Calendar Records Edge Function → fertility_events完全対応・バリデーション強化（2025/08/15）
- **完了**: 既存AI関数のfertility_events統合 → getUserFertilityData/predictFertileWindow改修（2025/08/15）
- **完了**: AI Tool Function最適化Phase 3 → 12ツールを7ツールに統合・インテント解析方式実装（2025/08/24）
  - 統合戦略: analyzeOvulation統合ツールでOvulation系5ツールをラップ
  - ログ改善: ユーザー入力→ツール選択可視化・LLM引数パターン解析対応
  - 型安全性強化: analyzeOvulation.tsのany型を具体的型定義に修正
- **完了**: 記録系ツール誤発動防止・UI改善実装 → プレフィックス方式＋ChatGPT風記録ボタン（2025/08/26）
  - Backend: 「記録:」プレフィックス検出によるツールフィルター実装
  - Frontend: メッセージ入力欄に📝記録ボタン追加（シンプル・スケーラブル設計）
  - 実装ファイル: togetherApi.ts、message-input.tsx、promptTemplates.ts
- **完了**: 排卵予測精度向上（点予測→確率分布） → BBT個人化・キャッシュ即時更新・確率分布計算実装（2025/08/16）
  - BBT判定の個人化: 36.5℃固定値を個人基準値に変更
  - キャッシュ改善: 最新イベント時刻でキャッシュ即時失効
  - 確率分布実装: EstimationResultにprobabilityProfile追加
  - 自然言語表現: getOvulationCountdownで確率を話し言葉に変換
  - Single Source of Truth強化: 全派生ツールがestimateOvulationの確率分布を共有
  
  <!-- ユーザー体験の具体的変化 -->
  <!-- Before: 「明後日14:30頃に排卵予定です」→ 外れた時「AIの予測は当てにならない」という失望 -->
  <!-- After: 「明後日14-16時が最も可能性が高く（32%）、12-18時の間に50%の確率です」→ 外れても「確率が低い時間帯だった」と納得 -->
  <!-- 
  この最適化により実現した体験：
  1. 不確実性の透明化: ユーザーは「絶対的な予測」ではなく「可能性の分布」として理解
  2. 行動計画の具体化: 「14:30に備える」から「12-18時の間で柔軟に対応」へ
  3. 信頼関係の構築: 外れても納得感があり、長期的な信頼関係を維持
  4. 個人差への対応: 低体温の人も「私には使えない」と諦めずに済む
  5. リアルタイム性: データ入力の価値を即座に実感できる
  
  これは妊活という不確実性の高い領域で、AIが「絶対的な答え」ではなく
  「一緒に可能性を探るパートナー」として機能する重要な転換点となった。
  -->
- **完了**: 排卵予測AI派生ツール群実装（2025/08/17）→ VOI測定計画・5軸身体評価・栄養最適化
  - planActionsForOvulation: VOI（情報価値）計算による最小測定で最大確信を得る測定スケジュール
  - assessCycleReadiness: HPO/HPA/HPT/エネルギー/ANSの5軸評価＋PCOS/FHA検出
  - optimizeNutritionForOvulation: 病態別栄養戦略（低GI食/EA増量）＋微量栄養素精密管理
  
  <!-- ユーザー体験の具体的変化 -->
  <!-- Before: 「バランスの良い食事を」→ 一般論で実践困難 -->
  <!-- After: 「PCOS疑い→今日の夕食は牡蠣2個（亜鉛16mg）と玄米（GI値55）でインスリン抵抗性改善」→ 具体的で科学的根拠に基づく行動 -->
  <!--
  この実装により実現した体験：
  1. 病態認識: PCOSやFHAの可能性を早期に検出し、適切な栄養戦略を選択
  2. 精密栄養管理: 「糖質制限」の画一的アプローチではなく、低GI食vsEA増量の個別化
  3. 微量栄養素の安全管理: ヨウ素の過剰摂取警告、フェリチン基準値に基づく鉄補充
  4. 実践可能性: 3日間の具体的食事プラン、買い物リスト、調理法まで提示
  5. 科学的信頼性: RCTエビデンスとWHO/医学基準に完全準拠
  
  「何を食べたらいいかわからない」から「私の体に必要な栄養が明確」への転換
  -->
- **完了**: コールドスタート問題の完全解決（2025/08/27）→ Bayesian推論による段階的精度向上実現
  - user_profilesテーブル拡張: オンボーディング時の基本情報（年齢、周期長、最終生理日）
  - Bayesianアプローチ実装: Prior（事前分布）× Likelihood（尤度）= Posterior（事後分布）
  - 段階的精度向上: 新規±2日 → 1-2周期±1日 → 十分なデータ±8時間
  - 2時間スロット精密予測: 「8/19 14-16時が32%の確率」など時刻単位の予測
  - 検証環境構築: 3段階のテストユーザー（cold-start/warming-up/established）
  
  <!-- ユーザー体験の具体的変化 -->
  <!-- Before: 「データがないから使えない」→ 新規ユーザーの離脱 -->
  <!-- After: 「プロファイルだけで±2日の予測」→ 使い始めから価値を実感 -->
  <!--
  このBayesian実装により実現した体験：
  1. 即座の価値提供: 初回から「Day 14頃（±2日）」という実用的な予測
  2. 成長を実感: データ入力するたびに予測精度が目に見えて向上
  3. 透明性の確保: 「データが少ないため幅が広い」という正直な説明
  4. 個人差への対応: 一般的な28日周期から個人パターンへ自然に移行
  5. 長期的なエンゲージメント: 精度向上がモチベーションとなり継続利用
  
  これにより「生物学的に早く妊娠したい女性」が初日から価値を感じ、
  使い続けることで「8/19 14-16時」という時刻単位の精密予測まで到達する、
  成長を共にするAIパートナーとしての体験を実現した。
  -->
- **完了**: インテント解析アーキテクチャ導入（2025/08/23）→ LLM負荷軽減・プロンプト最適化基盤構築
  - LLMツール選択最適化: 12ツール→7ツールに削減（42%削減）
  - analyze_ovulation実装: ユーザー質問のインテント解析→適切な既存関数の自動選択
  - Anthropicベストプラクティス準拠: snake_case命名・3-4文説明・when_to_use明記
  - 既存実装完全保持: estimateOvulation等の内部関数は一切変更せず、ラッパー層のみ追加
  - ログ最適化実装: 「ユーザー入力→ツール説明→LLM選択→パラメータ→実行」の完全可視化
  
  <!-- アーキテクチャ変更による体験向上 -->
  <!-- Before: LLMが12個のツールから選択ミス→「排卵について聞いたのに栄養の話？」 -->
  <!-- After: analyze_ovulation→インテント解析→正確な内部関数選択→「排卵26時間後、今夜がベスト」 -->
  <!--
  この最適化により実現した開発者体験：
  1. プロンプト最適化の科学的アプローチ: どの説明文でどのツールが選ばれるかデータ化
  2. ログ最適化によるデバッグ効率化: 問題の原因（ツール選択ミス vs パラメータ設定ミス）の即座特定
  3. システム内部の完全可視化: ブラックボックスだったLLM判断プロセスの透明化
  4. コード最適化の継続的改善: 実データに基づくツール説明文・プロンプトの改善サイクル
  5. Single Source of Truthの維持: 既存ロジック変更なしでインターフェース最適化
  
  これは「生物学的に早く妊娠したい女性」のための高精度AIシステムを支える、
  開発者がシステムを完全に理解・制御できる透明性の高いアーキテクチャの実現。
  -->
- **Git状況**: fertility_events基盤整備完了・排卵予測最適化完了・派生ツール群実装完了・インテント解析アーキテクチャ導入完了・動作確認済み
- **完了**: Phase 2 - Edge Function層の簡素化とバリデーション統一（2025/01/21）
  - 共通バリデーションスキーマ実装: _shared/fertilityEventSchemas.ts（DB制約と同一のZodスキーマ）
  - 統一エラーメッセージ定義: _shared/errorMessages.ts（日本語エラーメッセージ一元管理）
  - recordEvents.tsへバリデーション追加: AI Chatフローでも値域チェック実施
  - calendar-recordsから旧フロー削除: ExtendedRecordData直接受信を廃止、events形式のみ対応
  
  <!-- データフローの変更 -->
  <!-- Before: 2つの並行フロー -->
  <!-- 1. Frontend → ExtendedRecordData → calendar-records → handler内で変換 → DB -->
  <!-- 2. AI Chat → recordEvents.ts（バリデーションなし） → DB -->
  <!-- After: 統一フロー -->
  <!-- 1. Frontend → ExtendedRecordData → convertToFertilityEvents → events形式 → calendar-records → DB -->
  <!-- 2. AI Chat → recordEvents.ts（共通バリデーション適用） → DB -->
  <!-- 
  効果：
  - コード削減: convertToFertilityEvents重複削除（約200行）
  - エラー品質: DB制約エラー前にユーザーフレンドリーなメッセージ提示
  - 保守性: バリデーションルール変更が1箇所で完結
  - スケーラビリティ: サーバー側変換処理削除によりEdge Function負荷軽減
  -->

### 🎯 短期記憶最適化実装（2025/08/04完了）
**背景**: 「AIが私を覚えている」体験の実現 - セッション単位での完全な記憶保持

**追加したファイルと理由**:
- **shortTermMemory.ts**: セッション単位の会話継続性管理
  - buildMessageArray(): 完全な会話履歴からメッセージ配列構築
  - saveAssistantToolCall/saveToolResult: tool_calls/tool_call_idの正確な保存
  - 時間制限なし・メッセージ数制限なしの実装
- **functionCaller.ts**: LLMのtool_callsと実際の関数実行のブリッジ
  - execute(): getUserFertilityData等の関数を動的実行
  - エラーハンドリングとログ記録
- **contextManager.ts**: 全モジュールの統合レイヤー
  - processMessage(): エントリーポイント
  - 短期記憶・長期記憶・プロンプトの協調動作
- **longTermMemory.ts**: 長期記憶管理（将来実装用スケルトン）
- **promptTemplates.ts**: プロンプトテンプレート管理（In-Context Learning統合版に更新）

**削除・改修した内容**:
- togetherApi.ts: 10分制限・6メッセージ制限の撤廃
- Phase関連コメント・sessionHistory・functionCallHistoryの削除
- 3ステップAI推論パターンを削除し、マルチターンパターンへ移行

### 🎯 In-Context Learning統合実装（2025/08/05完了）
**背景**: 高度なAI推論実現 - ReActフォーマット・Chain of Thought・Few-Shot例の統合

**実装内容**:
- **promptTemplates.ts大幅改修**:
  - getSystemPrompt(): In-Context Learning統合プロンプトに置き換え
  - 分身としての思想・存在意義の明確化
  - ReActフォーマット誘導（Thought→Action→Observation→Response）
  - Chain-of-Thought指示（ステップバイステップ思考）
  - Few-Shot例によるFunction Calling学習促進
  - 禁止表現・推奨表現による出力品質管理

### 🎯 AI内部思考露出問題の解決（2025/08/10完了）
**背景**: AIの内部推論（[Thought]、[Action]、[Observation]）がUIに表示される重大なUX問題

**実装内容**:
- **二段ゲート実装（Together AI公式準拠）**:
  - Pass 1: ツール選択・実行（tools付き）
  - Pass 2: 最終応答生成（toolsなし + JSONモード）
  - createChatCompletionJSON関数追加（Structured Outputs対応）
  
- **JSON応答形式の強制**:
  - promptTemplates.ts: JSON形式（{"final": "応答"}）を最優先指示
  - response_format: JSON Schema定義による構造化出力
  - 内部思考の完全隠蔽を実現
  
- **Multi-turn対応の改善**:
  - shortTermMemory.ts: nameフィールド追加（Together AI公式例準拠）
  - togetherApi.ts: tool結果保存時に関数名を含める
  - assistant(tool_calls) → tool(results) → assistant(final)フローの保持

- **ストリーミング実装の技術詳細**:
  - **バックエンド（Edge Functions）**:
    - `StreamSanitizer`クラス: リアルタイムで内部思考を除去
    - `createChatCompletionStream`: Together AIのストリーミングAPI呼び出し
    - `processWithFunctionsStream`: Function Callingとストリーミングの統合
    - SSEフォーマット: `data: {"content": "..."}\n\n`形式で配信
    - エラーハンドリング: ストリーム中断時の適切な処理
  - **フロントエンド（Next.js）**:
    - `sendChatMessageStream`: ReadableStreamでSSE解析
    - `sendMessageStream`: プレースホルダーメッセージのリアルタイム更新
    - 既存のtypewriter効果との統合でスムーズな表示
    - デフォルトでストリーミングモード、失敗時に通常モードへフォールバック

### 🎯 時系列データモデル拡張（2025/08/12完了）
**背景**: 「いつがベストタイミングか」を明確に伝える - 時刻レベルの精密な排卵予測実現

**なぜ4種類の時刻付きデータが必要不可欠なのか**:
- **Menses（生理）+ 時刻**: 周期の起点。朝vs夜で1日のズレ防止、正確な周期計算の基準
- **OPK（排卵検査）+ 時刻**: 排卵24-48時間前のサイン。朝陽性→今夜、夜陽性→明日朝で戦略が変わる
- **BBT（基礎体温）+ 測定時刻**: 排卵確認と黄体機能評価。起床直後の信頼性担保
- **Intercourse（性交渉）+ 時刻**: タイミング評価。排卵との時間差で成功確率を計算

**ユーザー体験の革新**:
- Before: 「いつかわからない」不安 → 試行錯誤、ストレス
- After: 「今夜10時がベスト」確信 → 計画的行動、成功確率最大化

**実装内容**:
- **fertility_eventsテーブル**: 時系列イベント記録（event_type ENUM、JSONBペイロード）
- **自然言語時刻変換**: 「今朝」「昨夜」→ timestamptz への自動変換・信頼度スコア
- **daily_fertility_summaryビュー**: 既存システムとの互換性維持
- **段階的移行戦略**: 既存daily_health_recordsと共存、時刻重要データのみ新テーブルへ

**完了した機能（2025/08/12）**:
- **prepareFertilityRecord関数**: 自然言語→構造化データ変換（HITL対応）
  - 記録トリガー検出: 過去形、時間マーカー、数値、妊活用語など包括的パターン
  - 時刻正規化: 「今朝」→6:30、「昨夜」→22:00など自動推定
  - 信頼度スコア: 曖昧性を数値化してユーザー確認を促す
- **recordEvents関数**: 確認済みデータのDB保存
  - 冪等性キー: ハッシュベースで二重保存防止
  - 次のアクション提案: OPK陽性→タイミング推奨など文脈依存
  - 洞察生成: 高温期日数カウント、排卵予測
- **2パス構造の維持**: 既存アーキテクチャとの完全互換性
  - Pass 1: Function Calling（記録解析/確認要求）
  - Pass 2: JSON応答（確認結果/保存完了）

**技術的ポイント**:
- 一般パターン（OPK陽性から平均26時間）→ 個人パターン学習で精度向上
- 複合シグナル活用（OPK + 体温 + 頸管粘液）で±4時間の精度実現可能
- 既存UIは最小限変更（内部で時刻管理、表示は日付単位維持）

### 🎯 排卵予測精度向上実装（2025/08/15完了）
**背景**: 「超個別化サポート」実現 - ライフスタイル要因を含めた包括的な排卵予測

**追加した新イベントタイプ（5種類）**:
- **nutrition**: 食事・栄養データ（meal_type, foods, description）
- **sleep**: 睡眠データ（bedtime_hour, waketime_hour, duration_minutes）
- **stress**: ストレスレベル（level 0-10, category, description）
- **exercise**: 運動データ（type, duration_minutes, intensity）
- **supplement**: サプリメント（items配列, 漢方薬対応）

**実装内容**:
- **データベース拡張**:
  - 20250815120000_extend_fertility_events_types.sql作成
  - ENUMタイプに5つのイベント追加
  - パフォーマンス用インデックス（meal_type, exercise_type等）
  - fertility_insightsビュー（Raw/Derived分離設計）
  - 不要なデータ移行関数削除（過去データは低品質のため）

- **自動記録機能拡張**:
  - prepareFertilityRecord.ts: 5つ全タイプの検出パターン追加
    - シンプルで確実な検出（信頼度フィルタ0.5以上）
    - エラー防止機構（try-catch、null チェック）
    - 自然言語→構造化データ変換（「30分ヨガした」→ exercise イベント）
  - recordEvents.ts: 各イベントタイプに対応した提案ロジック
    - 栄養：葉酸摂取推奨、サプリ提案
    - 睡眠：7-8時間推奨、睡眠不足警告
    - 運動：適度な運動推奨、過度な運動警告
    - ストレス：リラックス方法提案、高ストレス警告
    - サプリ：漢方継続励まし、葉酸重要性

**新しいユーザー体験**:
```
ユーザー：「30分ヨガした。仕事でちょっとストレス溜まってる」
AI処理：exercise検出（ヨガ30分）+ stress検出（仕事ストレスLv6）
AI応答：「ヨガはストレス軽減と排卵の質向上に効果的です。仕事のストレスは適度な休憩とリラックスタイムで軽減しましょう。」
```



### 🎯 GitHub Actions CI/CD設定（2025/08/06完了）
**背景**: Edge Functions自動デプロイ基盤構築 - pushからデプロイまでの自動化

**追加したファイル**:
- **.github/workflows/deploy-staging.yml**: ステージング環境デプロイワークフロー
  - backendブランチへのpushで自動起動
  - Edge Functions デプロイ → オプションでSecrets設定
  - DBマイグレーションは手動実行（supabase db push）
- **.github/workflows/deploy-production.yml**: 本番環境デプロイワークフロー
  - mainブランチへのpushで自動起動
  - 10秒の安全確認待機時間付き
  - DBマイグレーションは手動実行（supabase db push）
- **.github/SETUP_SECRETS.md**: Secrets設定ガイドドキュメント

**最終修正内容（2025/08/06）**:
- Environment Secrets適切な設定（environment: staging/production追加）
- config.tomlのremotes設定をコメントアウト（CLIデプロイとの干渉防止）
- ワークフロー簡素化（supabase link削除、--project-ref直接指定）

**自動デプロイフロー**:
- backendブランチへpush → Staging環境へ自動デプロイ
- mainブランチへマージ → Production環境へ自動デプロイ

**必要なGitHub Environment Secrets**:
- STAGING_SUPABASE_ACCESS_TOKEN/PROJECT_REF（staging環境）
- PRODUCTION_SUPABASE_ACCESS_TOKEN/PROJECT_REF（production環境）
- API Keys設定はオプション（SET_FUNCTION_SECRETS変数で制御）
  - getFunctionCallPrompt()・getClosingPrompt()削除（統合プロンプトで十分）

- **contextManager.ts簡素化**:
  - buildFunctionCallArray()削除（未使用）
  - isNewSessionパラメータ削除（sessionIDで自動管理）
  - システムプロンプト取得をpromptTemplates.getSystemPrompt()に統一

- **ステートレスLLM設計の明確化**:
  - 各モジュールに設計意図コメント追加
  - Function Calling情報（tool_calls/tool_call_id）の永続化理由明記
  - メッセージ配列の完全な復元プロセスの文書化
  - "AIが私を覚えている"体験の技術的実現方法


- **✨ ストリーミング応答実装（2025/08/10）**:
  - SSE（Server-Sent Events）形式でリアルタイム応答
  - 体感速度向上：初回応答まで0.5秒以内
  - StreamSanitizerクラスで内部思考を確実に除去
  - チャンク単位の配信で長文でも段階的に読める
  - エラー時は非ストリーミングモードへ自動フォールバック
  - フロントエンドは既存のtypewriter効果を活用
- **✨ 基本的な会話ループ構造実装完了**:
  - セッションID管理（session_id、isNewConversation）
  - 同一セッション内の会話継続性（直近6件の会話を優先取得）
  - 文脈依存の対話が可能（「それって」「さっきの」が理解できる）
- **✨ Together AI公式マルチターンパターン実装（2025/08/04）**:
  - **メッセージ配列の正確な構築**
    - system → 履歴(user/assistant/tool) → currentUser の順序
    - tool_calls/tool_call_idの完全な保存と復元
    - セッション単位での完全な会話履歴保持
  - **Function実行フロー**
    - 1回目API呼び出し → tool_calls判定
    - Function実行 → tool結果保存
    - 2回目API呼び出し → 最終応答生成
  - **削除された旧実装**
    - 3ステップAI推論パターン（Step1/2/3）の完全削除
    - 10分制限・6メッセージ制限の撤廃
    - Phase関連のキャッシュ戦略（時間帯別TTL等）の削除

**マルチターン会話フロー（Together AI公式パターン）**:
```
【初回会話】
ユーザー：「調子はどう？」

メッセージ配列構築:
[
  {"role": "system", "content": "アイの人格定義..."},
  {"role": "user", "content": "調子はどう？"}
]

処理フロー：
  1. 1回目API呼び出し → tool_calls判定
  2. getUserFertilityData実行 → DB保存
  3. メッセージ配列再構築:
     [
       {"role": "system", "content": "アイの人格定義..."},
       {"role": "user", "content": "調子はどう？"},
       {"role": "assistant", "tool_calls": [{"id": "call_abc", "function": {"name": "getUserFertilityData"}}]},
       {"role": "tool", "tool_call_id": "call_abc", "content": "体温36.7度、生理3日目..."}
     ]
  4. 2回目API呼び出し → 最終応答生成

アイ：「基礎体温36.7度で安定してるね。生理3日目で体調も落ち着いてきたかな。」

【2回目（継続会話）】
ユーザー：「それって高温期？」

メッセージ配列構築（全履歴含む）:
[
  {"role": "system", "content": "アイの人格定義..."},
  {"role": "user", "content": "調子はどう？"},
  {"role": "assistant", "tool_calls": [...]},
  {"role": "tool", "tool_call_id": "call_abc", "content": "体温36.7度、生理3日目..."},
  {"role": "assistant", "content": "基礎体温36.7度で安定してるね..."},
  {"role": "user", "content": "それって高温期？"}  ← 現在のメッセージ
]

処理フロー：
  1. 1回目API呼び出し → tool_calls不要と判定
  2. 直接応答生成（前の文脈を完全理解）

アイ：「いいえ、36.7度は低温期の範囲だよ。生理3日目だから、今は低温期。高温期は通常37度前後まで上がるから、もう少し先になりそうだね。」
```

#### DoD基準
- **テスト**: t-Wada式TDD完全準拠（Red→Green→Refactor）
- **本番環境**: Real Database・Real API・モック最小化でテスト通過
- **1億ユーザー対応**: パフォーマンス・セキュリティ要件クリア
- **コミット**: テスト緑状態でのみcommit、CI通過必須


---

## ③ Architectural Constraints

### 採用技術スタック（Supabase, Expo Router…）
```
Backend: Supabase Edge Functions + Deno + TypeScript
Frontend: Next.js 14 + shadcn/ui + iOS優先開発
AI: Together AI + Function Calling + 妊活専用プロンプト
Database: Supabase + RLS + 妊活データスキーマ
決済: Stripe Checkout + Webhook + 月額サブスク
認証: Supabase Auth + JWT + Row Level Security
```

### 重要な非機能要件（TDD、Lean、スケーラブルな実装）
- **TDD**: t-Wada式準拠、テスト仕様書、後付け禁止
- **本番環境第一**: モック最小化、Real Environment Testing
- **スケーラビリティ**: 1億ユーザー前提のEdge Functions設計
- **妊活特化**: 生物学的時間制約を考慮したUX・レスポンス速度
- **iOS優先**: モバイルファーストな妊活体験

---

## ④ Directory & Key Files Map

### ファイル構造、ルールなど
```
LOVE-AI-app/
├── CLAUDE.md                           # 憲法版：公理・TDD・階層構造
├── CONTEXT.md                          # このファイル：コンテキスト限界対策
├── supabase-backend/
│   ├── CLAUDE.md                       # Backend専用：Supabase・Deno・Real Testing
│   ├── アイMVP（Supabase）完全仕様書.md    # 全機能仕様・DB設計
│   └── supabase/functions/
│       ├── create-checkout-session/    # Stripe決済処理
│       ├── stripe-webhook/             # Webhook処理
│       └── tests/                      # Deno Test + 本番環境テスト
├── frontend/
│   ├── CLAUDE.md                       # Frontend専用：Next.js・iOS・視覚的TDD
│   └── [Next.js 14 app structure]
└── tmux-ai-army-setup.sh              # AI軍団並列環境起動スクリプト
```

### Supabase edge function のファイル構造

### 📁 今後守るべきファイル構成（詳細レベル・責務分離）
-⚠️ 実装の際は、関数の目的（Purpose）・責務（Single Responsibility）を明確にコメントとして関数冒頭に必ず記載すること！

supabase-backend/
└── functions/
    ├── chat-message/
    │   ├── index.ts            ← Deno.serveエントリポイント
    │   ├── handler.ts          ← ビジネスロジック（GPT呼び出し、記録参照など）
    │   ├── types.ts            ← 入出力型定義
    │   ├── validators.ts       ← zodでバリデーション（入力保護）
    │   └── prompts.ts          ← プロンプトテンプレートなど（任意）
    │   └── function-calling.ts ← Together.aiのFunction Calling関数定義
    │
    ├── calendar-records/
    │   ├── index.ts
    │   ├── handler.ts
    │   ├── types.ts
    │   ├── validators.ts
    │   
    │
    └── _shared/
        ├── db.ts                ← DB操作ユーティリティ（getLatest, insertなど）
        ├── supabaseClient.ts    ← createClientでsupabase初期化
        ├── jwt.ts               ← JWTデコード／検証（sub抽出）
        ├── ai/
        │   └── togetherApi.ts   ← AI呼び出し用APIクライアント（fetch + error handling付き）
        └── prompts.ts (必要なら)
    ├── tests/
        ├── test_calendar_records.ts ← 一つのEdge functionsごとにテストを行う
        ├── test_chat_message.ts
        └── 

###   理想の責務分離マッピング（対応表）

| ファイル名 | 責務 |
| --- | --- |
| index.ts | Deno.serve、Routing、try-catchなどHTTP表層 |
| handler.ts | ビジネスロジック（AI応答生成、記録保存など） |
| validators.ts | 入力の構文・型検証（zod） |
| types.ts | リクエスト・レスポンスの型定義 |
| _shared/db.ts | Supabaseクエリロジック（再利用可能） |
| _shared/jwt.ts | トークン解析・認証 |
| _shared/supabaseClient.ts | Supabase初期化＋環境変数読み込み |
| _shared/ai/togetherApi.ts | 外部AI呼び出し（fetch + APIキー管理） |




#### 共通・認証関連
- **JWT認証**: `supabase/functions/_shared/jwt.ts`
- **DB操作**: `supabase/functions/_shared/supabaseClient.ts`
- **型定義**: `supabase/functions/_shared/types.d.ts`
- **RLS Policy**: アイMVP完全仕様書.md内のSQL定義
- **Database Schema**: users, daily_health_records, conversations, subscriptions テーブル

---

## ⑤ Testing

**憲法版に記載した内容をそのまま　テストスタイルの一貫性を保つ**

### t-Wada式TDD（憲法版CLAUDE.md参照）
1. **テストリスト作成**: ユーザフロー・ユースケース基準、観測容易性/制御容易性/小ささで並べ替え
2. **Red**: テストを1つ書いて失敗させる
3. **Green**: 最短の実装でテストを通す
4. **Refactor**: 必要な範囲だけ設計を整える
5. **ループ**: テストリストが空になるまで反復

### 本番環境第一原則
- **Real Database**: Supabase本番同等環境
- **Real API**: Together AI・Stripe Test mode
- **Real Device**: iOS Simulator・実ブラウザ
- **モック禁止**: DB操作・AI推論・UI描画・妊活計算

---

## ⑥「重要」マントラワークフロー

### 何か関数の実装開発、運用、保守のスケーラブルのためのコード更新、最適化を始める時は順番通りに行う

#### **Explore** → **Plan** → **Code** → **Commit**

### 1. Explore（探索フェーズ）
まず Claude に関連ファイル・画像・URL、CONTEXT を"読むだけ"依頼し、「まだコードは書かない」と明示する。

**LLM理解のための詳細**:
- コードに飛び込む前の**強制的な情報収集期間**
- 関連する既存実装・仕様書・テストファイルを把握
- 「実装はしない、理解のみ」を明確に指示
- Edge Functions間の依存関係・RLS policy影響を調査

### 2. Plan（計画フェーズ）  
取り組み方を立案させる。コンテキストに含めた情報からテスト計画（T wada）やEdge functionの目的など、そして計画の際はキーワード "think" → "think hard" → "think harder" → "ultrathink" の順で思考すると深くなる。

**LLM理解のための詳細**:
- **段階的思考深化**: "think"から"ultrathink"で思考品質を向上
- **t-Wada式テスト計画**: テストリスト作成・Red-Green-Refactor戦略
- **1億ユーザー影響**: スケーラビリティ・パフォーマンス考慮
- **ドキュメント保存**: GitHub Issue・仕様書への計画記録
- **復元点作成**: 後から実装をやり直す際の復旧基準

### 3. Code（実装フェーズ）
計画に従い実装。実装中も"解が妥当か"自己検証させる。

**LLM理解のための詳細**:
- 計画からの逸脱防止・定期的な計画との整合性確認
- t-Wada式TDD厳守（テストファースト）
- 本番環境でのReal Testing実行
- 妊活ドメイン知識との整合性確認

### 4. Commit（完了フェーズ）
変更をコミットし PR を作成。README や CHANGELOG 更新もこのタイミングが適切。

**LLM理解のための詳細**:
- **テスト緑状態確認**: 全テスト通過してからcommit
- **ドキュメント更新**: 機能追加時のREADME・仕様書更新
- **CI/CD通過**: GitHub Actions・品質ゲート通過
- **次タスク準備**: 完了したタスクのDoD確認・次期計画準備

### 重要性の根拠
**1と2が鍵。最初に調査・計画を挟まないと、Claude はすぐ実装に飛びがちで、深い思考が必要な問題で品質が落ちる。**

---


### 2025/07/25 Supabase Branching GitHub統合のためのremotes設定

#### 背景: GitHub統合による自動ブランチ同期の準備
**設定内容**: config.tomlへのremotes設定追加
```toml
# Remote環境設定（GitHub統合用）
[remotes.production]
project_id = "baheywtqtvjftacmriwy"  # アイMVP (本番環境)

[remotes.preview]  
project_id = "ourqineqprrboncyupcn"  # real-staging (プレビュー環境)
```

#### remotes設定の実際の動作（事実ベース）

1. **GitHub統合での自動適用**
   - Git pushすると、Supabaseの統合がconfig.tomlの変更を検知
   - 対応するSupabaseブランチに設定を自動適用
   - PRマージ時、ターゲットremoteの設定が適用される

2. **本番環境に反映される設定（限定的）**
   - 新しいマイグレーション
   - config.tomlで宣言されたEdge Functions
   - config.tomlで宣言されたStorageバケット
   - **反映されない**: API設定、Auth設定、seed.sql

3. **現在の手動デプロイ方法（変更なし）**
   - `supabase link --project-ref <project-id>`で環境切り替え
   - または`--project-ref`オプションを各コマンドで指定

#### 注意事項
- CLIの`--remote`オプションは存在しない（2024年7月時点）
- remotes設定はGitHub統合による自動デプロイ用
- 手動デプロイは従来通り`--project-ref`を使用

---

### 2025/08/01 Dashboard管理からCLI管理への完全移行

#### 背景と完了事項
- **移行理由**: Dashboard直接操作からマイグレーションファイル管理への統一
- **実施内容**: 全環境の履歴整備（本番17個・Staging17個の不整合解消）
- **成果**: CLIベースのマイグレーション管理体制確立

#### 🚀 マイグレーション運用クイックガイド

#### マイグレーションを行う前は必ずどのSupabase環境にリンクされているか確認
# 本番環境へ切り替え
  supabase link --project-ref baheywtqtvjftacmriwy

# Staging環境へ切り替え
  supabase link --project-ref ourqineqprrboncyupcn

# 現在のリンクを確認
  supabase projects list


**基本コマンド**
```bash
# 新規作成 ⚠️ タイムスタンプ(YYYYMMDDhhmmss)が自動生成される
supabase migration new [name]  # → migrations/[timestamp]_[name].sql

# ローカル適用
supabase db reset             # 全マイグレーション再実行

# リモート適用
supabase db push              # 環境へデプロイ
```

**開発フロー**
```
1. ローカル: supabase migration new → 編集 → db reset
2. Staging:  git push origin backend → 自動適用
3. 本番:     PR (backend→main) → マージで自動適用
```

## 必ずDb構造を更新する場合は新しいマイグレーションファイルを作成すべき理由：
  1. 既存ファイルは適用済みで再実行されない
  2. Supabaseの追跡システムが混乱を防ぐ
  3. 変更履歴が明確に保たれる

**トラブルシューティング**
| エラー | 解決方法 |
|--------|----------|
| Remote migration versions not found | `migration repair --status reverted [IDs]` |
| permission denied to grant role | 無視可（マイグレーションには影響なし） |
| multiple primary keys not allowed | `migration repair --status applied [ID]` |
| Invalid migration version format | ファイル名を`YYYYMMDDhhmmss_name.sql`形式に修正 |
| schema "cron" does not exist | `CREATE EXTENSION IF NOT EXISTS pg_cron;`を追加 |
| syntax error near "$" in cron.schedule | ネストしたドル引用符を通常の引用符に変更 |
| Migration partially applied | `migration repair [timestamp] --status applied`で履歴修正 |

#### 📝 重要な原則
- **現在のDB状態から差分生成**: 過去の履歴に依存しない
- **小さな単位で作成**: 1機能1マイグレーション
- **Dashboard直接編集禁止**: 必ずマイグレーション経由
- **ベースラインファイル必須**: 20250801030208_production_complete_schema.sql
- **命名規則厳守**: `YYYYMMDDhhmmss_description.sql`（Invalid version回避） ⚠️ 時刻部分 (hhmmss) は省略禁止！
- **migration repair活用**: 履歴不整合はrepairで修正可能

Migration Repairの仕組み

  通常の状態

  ローカル（ファイル）        リモート（履歴テーブル）
  ├── 001_create_users.sql   ├── 001 ✓ 適用済み
  ├── 002_add_column.sql     ├── 002 ✓ 適用済み
  └── 003_new_feature.sql    └── 003 ✓ 適用済み

  → 同期している = 問題なし

  問題が起きた状態（今回のケース）

  ローカル（ファイル）        リモート（履歴テーブル）
  ├── 001_create_users.sql   ├── 001 ✓ 適用済み
  ├── 002_add_column.sql     ├── （履歴なし）❌
  └── 003_new_feature.sql    └── （履歴なし）❌

  でも実際のDBには既にカラムが存在 = 適用済みなのに履歴がない！

  Migration Repairの役割

  supabase migration repair 002 --status applied
  これは「リモートの履歴テーブルに記録を追加」するだけ：

  ローカル（ファイル）        リモート（履歴テーブル）
  ├── 002_add_column.sql  →  ├── 002 ✓ 適用済み（修正で追加）

  重要なポイント

  1. DBは触らない - 履歴テーブルだけを修正
  2. SQLは実行しない - 既に適用済みという記録を残すだけ
  3. 同期を修復 - ローカルとリモートの認識を一致させる

  なぜ必要か？

  Dashboard直接編集 → DB変更済み
       ↓
  でも履歴テーブルには記録なし
       ↓
  CLIでpush → 「このカラム作るよ！」
       ↓
  DB「もう存在してるよ！」→ エラー
       ↓
  migration repair → 「適用済みって記録しとくね」
       ↓
  次回から正常動作

  つまり、実際のDB状態と履歴の不一致を解消するためのコマンドです！

**注**: 詳細な実装例や概念説明は必要に応じて公式ドキュメント（https://supabase.com/docs/guides/deployment/database-migrations）を参照

---

### 2025/08/09 Edge Functions Module not foundエラーとバンドルの重要性

#### 🚨 発生した問題
**エラー**: `Module not found: file:///tmp/.../source/supabase/functions/_shared/jwt.ts`
- **症状**: Edge Functionsデプロイ後、実行時に_sharedディレクトリのファイルが見つからない
- **影響**: 認証（jwt.ts）、CORS設定（cors.ts）、DB接続（supabaseClient.ts）が全て動作不能

#### 📚 バンドルとは何か？（駆け出しエンジニア向け）
**バンドル** = 複数のファイルを1つにまとめること

**日常生活の例え**：
```
引っ越し前：服はタンス、本は本棚、食器は食器棚
     ↓
引っ越し時：すべて段ボール箱に「バンドル」して運ぶ
```

**Edge Functionsでの実際**：
```
開発時（あなたのPC）：
supabase/functions/
├── _shared/           # 共通ツール
│   ├── jwt.ts        # 認証機能
│   └── cors.ts       # CORS設定
└── chat-message/      # チャット機能
    └── index.ts      # import '../_shared/jwt.ts'

デプロイ後（Supabaseサーバー）：
chat-message.bundle.js {
  // _shared/jwt.tsの内容も含まれる
  // chat-message/index.tsの内容も含まれる
}
```

#### 🔍 根本原因の分析
1. **import_map.json の@sharedエイリアス問題**
   - `"@shared/": "../_shared/"` が混乱を招いた
   - 相対パスとエイリアスが混在して不整合

2. **static_files設定の理解不足**
   - パスは**関数ディレクトリ基準**（config.toml基準ではない）
   - 正：`"../_shared/**/*.ts"` （chat-message/から見た相対パス）
   - 誤：`"./functions/_shared/**/*.ts"`

#### ✅ 実施した解決策

**Phase 1: インポートパスの統一**
```typescript
// 変更前（エイリアス使用）
import { corsHeaders } from '@shared/cors.ts';

// 変更後（相対パス統一）
import { corsHeaders } from '../_shared/cors.ts';
```

**Phase 2: config.toml修正**
```toml
[functions.chat-message]
static_files = [
  "../_shared/**/*.ts",     # 関数ディレクトリから見た相対パス
  "../_shared/**/*.d.ts",
  "../_shared/**/*.json"
]
```

**Phase 3: GitHub Actions検証追加**
```yaml
- name: Verify _shared is bundled
  run: |
    # 関数をダウンロードして検証
    supabase functions download chat-message
    # _sharedファイルの存在確認
    find "$FUNC_DIR" -path "*/_shared/jwt.ts" | grep -q .
```

#### 🎯 学んだ教訓

1. **バンドルは必須**
   - サーバーは別の場所にある → 必要なファイルをすべて送る必要
   - 含めないと認証・CORS・DB接続が全て失敗

2. **static_filesの相対パス理解**
   - 基準点は各関数のディレクトリ（chat-message/など）
   - config.tomlの場所ではない

3. **CI/CDでの検証重要性**
   - デプロイ後にバンドル内容を確認
   - 本番環境エラーを事前に防止


#### 🔗 関連ファイル
- `/supabase-backend/supabase/config.toml` - static_files設定
- `/supabase-backend/import_map.json` - インポートマップ（@sharedエイリアス削除済み）
- `/.github/workflows/deploy-staging.yml` - バンドル検証ステップ
- `/.github/workflows/deploy-production.yml` - 本番環境も同様に検証

