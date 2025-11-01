{-
Man of Steel Soundtrack - Audio Pattern Definitions
オーディオパターン定義

このモジュールは、Man of Steel風の低域ドラムパターンを生成します。

パターン設計哲学：
1. 疎密（Sparsity）: 20%の確率でドラムが鳴る = 5秒に1回程度の穏やかさ
2. 低域重視（Sub-bass Focus）: 40-80Hzの超低域で物理的な圧力感
3. ポリメーター（Polymeter）: 3:2や5:4の複雑なリズムで微妙な変化
4. 長期変化（Long-term Evolution）: 20-40分ごとのビルドフェーズ切り替え

風景的イメージ：
このパターンは「静かな夜の森に時折響く遠雷」のような穏やかさと、
「遠い山脈の向こうで鳴り響く雷鳴」のような壮大さを兼ね備えています。
-}

module Patterns where

-- TidalCyclesコアライブラリ / TidalCycles core library
import Sound.Tidal.Context

-- System libraries
import System.Random (randomRIO)


-- ==================== Base Drum Pattern ====================
-- 基本ドラムパターン

{-
bassDrumPattern
基本的な低域ドラムパターン

パラメータ:
  - drumProbability: ドラム発生確率（0.0-1.0）
  - freq: 周波数（Hz）、デフォルト60Hz

構造:
  4/4拍子、8th note基準（1小節に8回のチャンス）
  確率的に音を削減（degradeBy関数）

音響的効果:
  - 確率20% (0.2): 5秒に1回程度 → 静かな森の遠雷
  - 確率30% (0.3): 3秒に1回程度 → より規則的な鼓動
  - 確率10% (0.1): 10秒に1回程度 → 非常に疎らな静寂
-}

bassDrumPattern :: Double -> Pattern ControlMap
bassDrumPattern drumProbability =
    -- degradeBy: ランダムに音を削減する関数
    -- (1.0 - drumProbability): 削減率（確率20%なら80%削減）
    --
    -- 風景: degradeBy 0.8 = 10個の音符のうち2個だけ残す = 疎らな点描
    degradeBy (1.0 - drumProbability) $
    -- stack: 複数のパターンを重ね合わせる
    -- ここでは異なる周波数のドラムを重ねて厚みを出す
    stack [
        -- メイン低域ドラム（60Hz） / Main bass drum (60Hz)
        -- 風景: 心臓の鼓動、大地の震え
        s "bassDrum" #
        n (choose [60, 55, 65]) #  -- 周波数を微妙に変化（60Hz中心、±5Hzの揺らぎ）
        gain 0.5 #                  -- 音量50%（控えめ）
        room 0.8 #                  -- リバーブ送信量80%（深い残響）
        pan (range (-0.2) 0.2 $ slow 8 sine),  -- パンニング: ゆっくり左右に揺れる

        -- サブベース（40Hz） / Sub-bass (40Hz)
        -- 5回に1回だけ重ねて超低域の圧力感を追加
        -- 風景: 遠い雷鳴の最低音、体で感じる振動
        sometimes (
            s "bassDrum" #
            n 40 #                  -- 1オクターブ下の40Hz
            gain 0.3 #              -- より控えめな音量
            room 0.9 #              -- さらに深い残響
            pan 0                   -- 中央定位（低域は中央が効果的）
        )
    ]


{-
evolvedDrumPattern
進化するドラムパターン（ビルドフェーズ対応）

パラメータ:
  - density: 密度パラメータ（0.0-1.0）
    0.15 = Phase 1「静かな導入部」
    0.25 = Phase 2「緩やかな高揚」
    0.20 = Phase 3「安定した持続」

風景的変化:
  - density 0.15: 深夜の森、ほとんど無音、時折遠くで何かが動く気配
  - density 0.25: 夜明け前、生き物が目覚め始める穏やかな活気
  - density 0.20: 昼下がり、落ち着いた日常の音風景
-}

evolvedDrumPattern :: Double -> Pattern ControlMap
evolvedDrumPattern density =
    let
        -- 密度をドラム確率に変換 / Convert density to drum probability
        -- density * 2 で0.15→30%, 0.25→50%の確率範囲に拡大
        drumProb = density * 2

        -- 周波数範囲を密度で変化 / Vary frequency range with density
        -- 低密度: 60Hz中心（深く落ち着いた音）
        -- 高密度: 70Hz中心（少し明るく活発な音）
        freqCenter = 60 + (density * 20)  -- 60-64Hz範囲
    in
    degradeBy (1.0 - drumProb) $
    stack [
        -- メインドラム / Main drum
        s "bassDrum" #
        n (choose [freqCenter, freqCenter - 5, freqCenter + 5]) #
        gain (0.4 + (density * 0.2)) #  -- 密度が高いほど少し大きい音量
        room 0.8 #
        pan (range (-0.3) 0.3 $ slow (16 - (density * 8)) sine),  -- 密度が高いほど速くパンニング

        -- サブベース（時々） / Sub-bass (sometimes)
        -- 密度に応じて発生頻度を変更
        sometimesBy density (
            s "bassDrum" #
            n 40 #
            gain 0.3 #
            room 0.9 #
            pan 0
        )
    ]


{-
restfulPattern
静寂を生み出すパターン

このパターンは意図的に「何も鳴らさない時間」を作り出します。
連続的な音よりも、静寂と音のコントラストが Man of Steel サウンドの鍵。

風景: 嵐の前の静けさ、大聖堂の中の静謐な時間、深夜の無音
-}

restfulPattern :: Pattern ControlMap
restfulPattern =
    -- silence: 完全な無音
    -- 8小節に1小節だけドラムを鳴らし、残り7小節は無音
    --
    -- これにより「音楽を聴いている」というより
    -- 「遠くで何かが鳴っている気配を感じる」という微妙な体験を生み出す
    slowcat [
        silence,  -- 無音
        silence,  -- 無音
        silence,  -- 無音
        bassDrumPattern 0.1,  -- 非常に疎らなドラム（10%確率）
        silence,  -- 無音
        silence,  -- 無音
        silence,  -- 無音
        silence   -- 無音
    ]


{-
buildupPattern
ビルドアップパターン（フェーズ移行時の架け橋）

Phase 1 → Phase 2への移行時に使用
徐々に密度を上げていくことで、聴覚的な違和感なくフェーズ転換

風景: 夜明けの光が徐々に広がる、波が少しずつ大きくなる
-}

buildupPattern :: Double -> Double -> Int -> Pattern ControlMap
buildupPattern startDensity endDensity bars =
    let
        -- bars小節かけて startDensity から endDensity へ線形補間
        -- Linear interpolation over 'bars' measures
        densityPattern = range startDensity endDensity $ slow (fromIntegral bars) sine
    in
    evolvedDrumPattern <$> densityPattern


-- ==================== Utility Functions ====================
-- ユーティリティ関数

{-
applyProbability
確率的にパターンを適用するヘルパー関数

使用例:
  applyProbability 0.3 myPattern
  → 30%の確率でmyPatternを再生、70%は無音
-}

applyProbability :: Double -> Pattern a -> Pattern a
applyProbability prob pattern =
    degradeBy (1.0 - prob) pattern


{-
varyFrequency
周波数を範囲内でランダムに変化させる

使用例:
  varyFrequency 60 5
  → 55-65Hzの範囲でランダムに周波数変化
  → 機械的でない自然な揺らぎ

風景: 生きた楽器の微妙なピッチの揺れ、人間の声の自然なビブラート
-}

varyFrequency :: Double -> Double -> Pattern Double
varyFrequency center range =
    choose [center - range .. center + range]


-- ==================== Preset Patterns ====================
-- プリセットパターン

{-
phase1Pattern
Phase 1「静かな導入部」のプリセット

特徴:
  - 密度15% = 非常に疎ら
  - 周波数60Hz中心 = 深く落ち着いた低音
  - 音量控えめ = 意識の奥底で支える存在感

風景: 深夜の森、時折遠くで何かが動く気配、星空の下の静寂
-}

phase1Pattern :: Pattern ControlMap
phase1Pattern = evolvedDrumPattern 0.15


{-
phase2Pattern
Phase 2「緩やかな高揚」のプリセット

特徴:
  - 密度25% = 少し活発に
  - 周波数65Hz中心 = 少し明るい音色
  - 音量やや上昇 = より存在感を持つ

風景: 夜明け前、鳥が鳴き始める、生命の気配が徐々に満ちてくる
-}

phase2Pattern :: Pattern ControlMap
phase2Pattern = evolvedDrumPattern 0.25


{-
phase3Pattern
Phase 3「安定した持続」のプリセット

特徴:
  - 密度20% = Phase 1とPhase 2の中間
  - 長期的な安定感 = 集中作業に最適
  - 予測可能性と変化のバランス

風景: 昼下がりの穏やかな日常、川のせせらぎ、心地よいルーティン
-}

phase3Pattern :: Pattern ControlMap
phase3Pattern = evolvedDrumPattern 0.20


-- ==================== Main Execution Function ====================
-- メイン実行関数

{-
playPhase
指定されたフェーズのパターンを再生

使用例:
  playPhase 1  -- Phase 1を再生
  playPhase 2  -- Phase 2を再生
  playPhase 3  -- Phase 3を再生

このfunctionは soundtrack start コマンドから自動呼び出しされます
-}

playPhase :: Int -> IO (Pattern ControlMap)
playPhase phaseNum = do
    putStrLn $ "[INFO] Starting Phase " ++ show phaseNum
    case phaseNum of
        1 -> do
            putStrLn "  → Phase 1: 静かな導入部 (density 15%)"
            putStrLn "  → Sonic landscape: 深夜の森、時折遠くで何かが動く気配"
            return phase1Pattern
        2 -> do
            putStrLn "  → Phase 2: 緩やかな高揚 (density 25%)"
            putStrLn "  → Sonic landscape: 夜明け前、鳥が鳴き始める穏やかな活気"
            return phase2Pattern
        3 -> do
            putStrLn "  → Phase 3: 安定した持続 (density 20%)"
            putStrLn "  → Sonic landscape: 昼下がりの穏やかな日常、心地よいルーティン"
            return phase3Pattern
        _ -> do
            putStrLn "  → Unknown phase, defaulting to Phase 1"
            return phase1Pattern


{-
使用方法 / Usage:

1. GHCi手動テスト:
   > :load Patterns.hs
   > d1 $ phase1Pattern
   > hush

2. 密度を手動調整:
   > d1 $ evolvedDrumPattern 0.3  -- 30%密度

3. ビルドアップテスト:
   > d1 $ buildupPattern 0.15 0.25 16  -- 16小節かけて15%→25%

4. 自動実行（soundtrack CLI）:
   soundtrack start コマンドがphases.jsonに基づいて自動切り替え

パラメータ調整ガイド / Parameter tuning guide:

drumProbability（ドラム確率）:
  - 0.05-0.15: 非常に静か、瞑想的、深夜の森
  - 0.15-0.25: 穏やか、作業用、昼下がりの公園
  - 0.25-0.40: やや活発、集中力を要する作業、朝のカフェ
  - 0.40以上: 活発すぎて集中を妨げる可能性

density（密度）:
  - 0.10-0.20: Phase 1推奨、導入部
  - 0.20-0.30: Phase 2-3推奨、メイン
  - 0.30以上: 使用非推奨、集中力低下の恐れ

音響設計の意図 / Acoustic design intent:

このパターンは、Hans ZimmerのMan of Steelサウンドトラックの以下の特徴を再現：
1. ミニマリズム: 音数を極限まで減らし、各音に意味を持たせる
2. 低域の物理性: 40-80Hzの超低域で「聴く」より「感じる」体験
3. 長時間耐性: 24時間聴き続けても飽きない変化と予測不可能性
4. 空間感: 残響（room 0.8-0.9）で大聖堂のような壮大さ

参考 / References:
- Hans Zimmer "Man of Steel" analysis
- TidalCycles degradeBy: https://tidalcycles.org/docs/reference/alteration/#degradeby
- TidalCycles stack: https://tidalcycles.org/docs/reference/combining/#stack
-}


-- ==================== Orchestra Layer Patterns (P3 Feature) ====================
-- オーケストラレイヤーパターン（P3機能）

{-
Orchestra Layer - Strings Sustain Pattern
オーケストラレイヤー - 弦セクションサステインパターン

Man of Steelサウンドトラックの特徴的な「弦の持続音」を再現
低域ドラムの上に、-18dB以下の控えめな音量で弦セクションのサステインを重ねます

音響的意図 / Acoustic intent:
- Open 5th (C-G, D-A等): 曖昧な和声、決定的でない空間感
- pp-mp (very soft to medium soft): 背景和声、主張しすぎない
- Whole notes: 8拍（2小節）の長いサステイン、呼吸のような長さ
- -18dB attenuation: 基本ドラムより十分に低い音量

MIDI note mapping / MIDI音階マッピング:
  C3 (48)  = 低音弦（チェロ、コントラバス低域）
  G3 (55)  = 中音弦（ヴィオラ、チェロ高域）
  D4 (62)  = 高音弦（ヴァイオリン低域）

Example chord: C-G-D = "空を見上げる感覚、何かが始まる予感"

Usage / 使用方法:
  m1 $ stringsSustainPattern      -- 弦セクション開始
  m1 silence                       -- 弦セクション停止

風景的イメージ:
  「夜明けの空に広がる薄い雲、ゆっくりと色づいていく地平線」
-}
stringsSustainPattern :: Pattern ControlMap
stringsSustainPattern = slow 2 $ stack [
    -- Low strings (C3) - チェロ・コントラバス
    note "48" # s "orchestra" # velocity "40" # gain "0.3" # room "0.9",

    -- Mid strings (G3) - ヴィオラ・チェロ高域
    note "55" # s "orchestra" # velocity "45" # gain "0.3" # room "0.9",

    -- High strings (D4) - ヴァイオリン
    note "62" # s "orchestra" # velocity "50" # gain "0.35" # room "0.9"
  ]

{-
Note: この実装は概念的なものです
Actual MIDI output requires:
1. tidal-midi package installation
2. MIDI port configuration (IAC Driver)
3. External VST/AU orchestral library (e.g., Spitfire Audio BBC SO)
4. Proper MIDI stream setup in Boot.hs (m1 stream)

For detailed setup, see: docs/ORCHESTRA_SETUP.md
-}


{-
Orchestra Layer - Brass Sostenuto Pattern
オーケストラレイヤー - 金管セクションソステヌートパターン

Phase 2（40分経過後）から追加される金管セクションのサステイン
弦セクションよりやや厚みのある、重厚な低域サポート

音響的意図 / Acoustic intent:
- Lower register (Bb2-F3): ホルン、トロンボーン低域
- mp (medium soft): 弦より僅かに存在感あり
- Gradual crescendo: ppから開始し、徐々にmpまで
- Triggered in Phase 2: 40分経過後、音楽的高揚の合図

MIDI note mapping / MIDI音階マッピング:
  Bb2 (46) = 低音金管（トロンボーン、チューバ）
  F3  (53) = 中音金管（ホルン低域）
  C4  (60) = 高音金管（ホルン高域、トランペット低域）

Example chord: Bb-F-C = "荘厳な城門が開く音、壮大な行進の開始"

Usage / 使用方法:
  m2 $ brassSostenu toPattern     -- 金管セクション開始（Phase 2）
  m2 silence                       -- 金管セクション停止

風景的イメージ:
  「山の向こうから昇る太陽、朝霧が徐々に晴れていく壮大な瞬間」
-}
brassSostenuPattern :: Pattern ControlMap
brassSostenuPattern = slow 4 $ stack [
    -- Low brass (Bb2) - トロンボーン・チューバ
    note "46" # s "orchestra" # velocity "50" # gain "0.35" # room "0.85",

    -- Mid brass (F3) - ホルン低域
    note "53" # s "orchestra" # velocity "55" # gain "0.35" # room "0.85",

    -- High brass (C4) - ホルン高域
    note "60" # s "orchestra" # velocity "60" # gain "0.4" # room "0.85"
  ]

{-
Crescendo implementation / クレッシェンド実装:
金管セクションは、Phase 2開始時にppから始まり、徐々にmpまで成長します

Example with dynamic envelope:
  m2 $ brassSostenuPattern # gain (slow 8 $ range 0.2 0.4 sine)

This creates an 8-cycle (32-beat) crescendo from pp (gain 0.2) to mp (gain 0.4)
8サイクル（32拍）かけてpp（gain 0.2）からmp（gain 0.4）へのクレッシェンド
-}


{-
Orchestra Layer Guidelines / オーケストラレイヤーガイドライン

1. Volume balance / 音量バランス:
   - Drums: -14 dB (reference, 基準)
   - Strings: -18 dB (4 dB lower, 4dB低い)
   - Brass: -16 dB (2 dB lower, 2dB低い)

   This ensures orchestra remains as "background harmonic color"
   オーケストラが「背景和声色」として機能することを保証

2. Reverb settings / リバーブ設定:
   - room 0.85-0.9: Large hall reverb
   - 弦・金管ともに大ホールリバーブで空間感を統一

3. Velocity ranges / ベロシティ範囲:
   - pp (pianissimo): 40-45 velocity
   - mp (mezzo-piano): 50-60 velocity
   - NEVER exceed mf (mezzo-forte, 70+) for background layer
   - 背景レイヤーではmf（70以上）を超えないこと

4. Timing / タイミング:
   - Strings: From Phase 1 (0 min), Phase 1から（0分）
   - Brass: From Phase 2 (40 min), Phase 2から（40分）
   - Stop: User configurable via orchestraEnabled, 設定で制御可能

5. MIDI channel allocation / MIDIチャンネル割り当て:
   - Channel 1: Strings section, 弦セクション
   - Channel 2: Brass section, 金管セクション
   - Channel 3-16: Reserved for future expansion, 将来の拡張用

風景的総評 / Overall landscape imagery:
オーケストラレイヤーは「空の色」のようなもの
- 弦セクション = 夜明けの淡い青、優しく包み込む
- 金管セクション = 朝日の金色、希望と力強さ

ドラムが「大地の鼓動」なら、オーケストラは「空の色彩」
Together, they create a complete sonic landscape
一緒に、完全な音響風景を創造します

参考 / References:
- Hans Zimmer orchestration techniques
- Film music underscoring principles
- Spitfire Audio BBC Symphony Orchestra
- TidalCycles MIDI: https://tidalcycles.org/docs/configuration/midi/
-}
