{-# LANGUAGE OverloadedStrings #-}

{-
TidalCycles Runner
------------------

このモジュールは CLI から自動起動され、TidalCycles を立ち上げて
Man of Steel 風の低域ドラムパターンを常時再生する。

役割:
1. SuperCollider への接続 `bootstrapTidal`
2. config.json の `drumProbability` を読み込み、確率的なドラム密度を決定
3. `phases.json` が存在する場合は density のヒントとして利用
4. パターンを `streamReplace` で d1 チャンネルに流し込み、永続ループ

風景イメージ:
「遠雷が時折響く大聖堂」で常に鼓動している低域ドラム。
-}

module Main where

import Control.Concurrent (threadDelay)
import Control.Exception (SomeException, try)
import Control.Monad (forever)
import Data.Aeson (eitherDecodeFileStrict')
import Data.Aeson.Types (FromJSON(..), withObject, (.:?), (.!=))
import System.Directory (getHomeDirectory)
import System.FilePath ((</>))

import Sound.Tidal.Context

import Boot (bootstrapTidal, defaultCPS)
import Config (loadConfig, drumProbabilityToFraction, SoundtrackConfig(..))
import qualified Patterns

-- | フェーズ設定用の簡易データ型（phases.json を読むため）
data PhaseSpec = PhaseSpec
  { density :: Double
  } deriving (Show)

instance FromJSON PhaseSpec where
  parseJSON = withObject "PhaseSpec" $ \v ->
    PhaseSpec <$> v .:? "density" .!= 0.20

main :: IO ()
main = do
  putStrLn "[INFO] Starting Man of Steel Tidal runner..."

  config <- loadConfig
  tidal <- bootstrapTidal
  configureTempo tidal config

  densities <- loadPhaseDensities

  let baseDensity = clampDensity (drumProbabilityToFraction config * 1.5)
      timelinePattern = buildTimeline densities baseDensity

  streamReplace tidal 1 timelinePattern

  putStrLn "[SUCCESS] Tidal runner initialised (stream d1 engaged)"
  putStrLn "[INFO] Waiting for CLI scheduler updates..."

  forever $ threadDelay (60 * 1000 * 1000) -- keep process alive (60秒間隔で軽く待機)


configureTempo :: Stream -> SoundtrackConfig -> IO ()
configureTempo tidal config = do
  let bpm = 100 -- 固定: Man of Steel 風のゆったり壮大さ
      cpsValue = defaultCPS
  cps cpsValue
  putStrLn $ "[INFO] Tempo set to " ++ show bpm ++ " BPM (cps = " ++ show cpsValue ++ ")"


buildTimeline :: [Double] -> Double -> Pattern ControlMap
buildTimeline densities baseDensity =
  let phasePatterns = map Patterns.evolvedDrumPattern densities
      fallback = Patterns.evolvedDrumPattern baseDensity
      -- slowcatでフェーズを繋ぎ、fallbackを背面に配置して常時鳴らす
      sequenced = slowcat phasePatterns
  in stack [fallback, slow 4 sequenced]


loadPhaseDensities :: IO [Double]
loadPhaseDensities = do
  home <- getHomeDirectory
  let phasesPath = home </> ".config" </> "man-of-steel-soundtrack" </> "phases.json"
  result <- try (eitherDecodeFileStrict' phasesPath) :: IO (Either SomeException (Either String [PhaseSpec]))
  case result of
    Right (Right specs) ->
      let densities = map (clampDensity . density) specs
      in if null densities
         then pure defaultTimeline
         else pure densities
    _ -> pure defaultTimeline


defaultTimeline :: [Double]
defaultTimeline = map clampDensity [0.15, 0.25, 0.20]


clampDensity :: Double -> Double
clampDensity = max 0.05 . min 0.90
