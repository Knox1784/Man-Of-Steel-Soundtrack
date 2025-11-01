{-
Man of Steel Soundtrack - Polymeter Helper Functions
ポリメーターヘルパー関数

ポリメーター（Polymeter）とは:
異なる長さのリズムパターンを同時に演奏することで、
複雑で予測不可能な変化を生み出す技法。

例: 3拍子と2拍子を同時に演奏 → 6拍子で1周期完成
     |1  2  3 |1  2  3 |  (3拍子)
     |1  2  |1  2  |1  2  |  (2拍子)

風景的イメージ:
ポリメーター = 2つの異なる速さで回る歯車、時折ピタリと噛み合う瞬間の快感
-}

module Polymeter where

import Sound.Tidal.Context

-- ==================== 3:2 Polymeter ====================
-- 3拍子と2拍子の組み合わせ

{-
polymeter3_2
3:2ポリメーターパターン

構造:
  - 3拍子パターン: |●--|●--|●--|
  - 2拍子パターン: |●-|●-|●-|
  - 6拍で1周期

音響的効果:
  規則的だが予測不可能な微妙な変化
  Hans Zimmerがよく使う「ずれていく感覚」

風景: 波が寄せては返すリズムと、心臓の鼓動が微妙にずれていく感覚
-}

polymeter3_2 :: Pattern a -> Pattern a
polymeter3_2 pattern =
    -- fast 3: 3倍速で再生（3拍子）
    -- slow 2: 2倍遅く再生（実質2拍子相当）
    fast 3 $ slow 2 $ pattern


-- ==================== 5:4 Polymeter ====================
-- 5拍子と4拍子の組み合わせ

{-
polymeter5_4
5:4ポリメーターパターン

構造:
  - 5拍子パターン: |●----|●----|●----|●----|●----|
  - 4拍子パターン: |●---|●---|●---|●---|●---|
  - 20拍で1周期

音響的効果:
  より複雑で長周期の変化
  20秒〜30秒かけてゆっくりと位相がずれていく

風景: 月の満ち欠けと潮の満ち引き、長期的な自然のサイクル
-}

polymeter5_4 :: Pattern a -> Pattern a
polymeter5_4 pattern =
    fast 5 $ slow 4 $ pattern


-- ==================== Random Polymeter ====================
-- ランダムポリメーター

{-
randomPolymeter
ランダムな比率でポリメーターを適用

パラメータ:
  - probability: ポリメーター適用確率（0.0-1.0）
  - pattern: 元パターン

使用例:
  randomPolymeter 0.15 myPattern
  → 15%の確率で3:2または5:4ポリメーターを適用

風景: 時々吹く変則的な風、予測できない自然の気まぐれ
-}

randomPolymeter :: Double -> Pattern a -> Pattern a
randomPolymeter probability pattern =
    sometimesBy probability $
    choose [
        polymeter3_2 pattern,  -- 50%の確率で3:2
        polymeter5_4 pattern   -- 50%の確率で5:4
    ]


{-
使用例 / Examples:

1. 基本的な3:2ポリメーター:
   d1 $ polymeter3_2 $ s "bassDrum"

2. 5:4ポリメーター:
   d1 $ polymeter5_4 $ s "bassDrum"

3. ランダムポリメーター（15%確率）:
   d1 $ randomPolymeter 0.15 $ s "bassDrum"

4. 通常パターンと組み合わせ:
   d1 $ stack [
       bassDrumPattern 0.2,              -- メインパターン
       randomPolymeter 0.1 $ s "bassDrum"  -- 時々ポリメーター
   ]
-}
