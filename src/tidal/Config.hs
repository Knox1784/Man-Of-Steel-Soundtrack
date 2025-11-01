{-
Man of Steel Soundtrack - Configuration Reader (Haskell)
設定読み込み（Haskell側）

このモジュールは、Python側で作成されたJSON設定ファイルを
Haskell（TidalCycles）側で読み込む機能を提供します。

設定ファイルパス:
  ~/.config/man-of-steel-soundtrack/config.json

読み込む設定:
  - drumProbability: ドラム確率（%）
  - reverbTime: 残響時間（秒）
  - buildSpeed: ビルド速度（分）

Note: Haskell側で必要な設定は限定的
      （ほとんどの設定はPython側で処理）
-}

{-# LANGUAGE OverloadedStrings #-}
{-# LANGUAGE DeriveGeneric #-}

module Config where

import Data.Aeson (FromJSON, ToJSON, decode)
import qualified Data.ByteString.Lazy as B
import GHC.Generics (Generic)
import System.Directory (getHomeDirectory)
import System.FilePath ((</>))


-- ==================== Configuration Data Type ====================
-- 設定データ型

{-
SoundtrackConfig
サウンドトラック設定のHaskell表現

JSON例:
{
  "drumProbability": 20,
  "reverbTime": 8.0,
  "buildSpeed": 30
}
-}

data SoundtrackConfig = SoundtrackConfig
    { drumProbability :: Double  -- ドラム確率（%、Haskellでは0.0-1.0に変換）
    , reverbTime :: Double       -- 残響時間（秒）
    , buildSpeed :: Int          -- ビルド速度（分）
    } deriving (Show, Generic)

-- JSON自動デコード設定 / Automatic JSON decoding
instance FromJSON SoundtrackConfig


-- ==================== Default Configuration ====================
-- デフォルト設定

{-
defaultConfig
デフォルト設定値

JSONファイルが見つからない場合や読み込みに失敗した場合に使用
-}

defaultConfig :: SoundtrackConfig
defaultConfig = SoundtrackConfig
    { drumProbability = 20.0  -- 20%
    , reverbTime = 8.0        -- 8秒
    , buildSpeed = 30         -- 30分
    }


-- ==================== Configuration Loading ====================
-- 設定読み込み

{-
loadConfig
設定ファイルを読み込む

処理フロー:
1. ホームディレクトリ取得
2. 設定ファイルパス構築
3. JSONファイル読み込み
4. デコード＆パース
5. 失敗時はデフォルト値使用

戻り値:
  IO SoundtrackConfig
-}

loadConfig :: IO SoundtrackConfig
loadConfig = do
    -- ホームディレクトリ取得 / Get home directory
    homeDir <- getHomeDirectory
    let configPath = homeDir </> ".config" </> "man-of-steel-soundtrack" </> "config.json"

    putStrLn $ "[INFO] Loading config from: " ++ configPath

    -- ファイル読み込み / Read file
    configData <- B.readFile configPath

    -- JSONデコード / Decode JSON
    case decode configData of
        Just config -> do
            putStrLn "[SUCCESS] Config loaded successfully"
            putStrLn $ "  drumProbability: " ++ show (drumProbability config) ++ "%"
            putStrLn $ "  reverbTime: " ++ show (reverbTime config) ++ " seconds"
            putStrLn $ "  buildSpeed: " ++ show (buildSpeed config) ++ " minutes/phase"
            return config
        Nothing -> do
            putStrLn "[WARNING] Failed to parse config, using defaults"
            return defaultConfig


-- ==================== Utility Functions ====================
-- ユーティリティ関数

{-
drumProbabilityToFraction
ドラム確率（%）をTidalCycles用の0.0-1.0に変換

例:
  20% → 0.2
  30% → 0.3
-}

drumProbabilityToFraction :: SoundtrackConfig -> Double
drumProbabilityToFraction config =
    drumProbability config / 100.0


{-
使用例 / Usage:

1. 設定読み込み:
   config <- loadConfig

2. ドラム確率取得:
   let prob = drumProbabilityToFraction config
   d1 $ degradeBy (1.0 - prob) $ s "bassDrum"

3. デフォルト設定使用:
   let config = defaultConfig
   print $ drumProbability config  -- 20.0
-}
