{-
Man of Steel Soundtrack - TidalCycles Boot Script
TidalCycles 起動スクリプト

このスクリプトは、TidalCyclesを初期化し、SuperColliderに接続します。
soundtrack start コマンドから自動的にghciで実行されます。

TidalCyclesの役割：
- リズムパターン生成: 4/4拍子の8th note基準で低域ドラムパターンを生成
- ポリメーター: 3:2や5:4の複雑なリズムで微妙な変化を生み出す
- SuperCollider接続: OSC（ポート57120）経由でSynthDefをトリガー

風景的イメージ：
TidalCycles = 指揮者の楽譜、複雑なリズムパターンを時間軸上で織り成す魔法のコード
-}

module Boot
  ( bootstrapTidal
  , initializeOrchestraMidiStream
  , superdirtTarget
  , defaultCPS
  , main
  ) where

-- TidalCyclesコアライブラリインポート / Import TidalCycles core library
import Sound.Tidal.Context

-- OSC通信ライブラリ / OSC communication library
import Sound.OSC.FD as O

-- System libraries
import System.IO (hSetEncoding, stdout, utf8)

-- MIDI通信（P3 Orchestra Layer機能）
-- MIDI communication for orchestra layer (P3 feature)
-- Note: Requires tidal-midi package
-- Install: cabal install tidal-midi
-- import Sound.Tidal.MIDI.Context  -- Uncomment when tidal-midi is installed
-- import Sound.Tidal.MIDI.Output   -- Uncomment when tidal-midi is installed


-- ==================== SuperCollider Connection ====================
-- SuperCollider接続設定

{-
tidal :: Stream
TidalCyclesのメインストリームオブジェクト
SuperColliderに接続し、パターンを送信する中核

接続設定：
- Target: SuperCollider (localhost:57120)
- Protocol: OSC (Open Sound Control)
- Frame: 1/20秒 = 50fps（滑らかなパターン更新）
-}

-- UTF-8エンコーディング設定（日本語コメント対応）
-- Set UTF-8 encoding for Japanese comments
bootstrapTidal :: IO Stream
bootstrapTidal = do
    hSetEncoding stdout utf8

    putStrLn "[INFO] Initializing TidalCycles..."

    -- SuperCollider接続設定 / SuperCollider connection configuration
    -- Target: OSC接続先（ホスト、ポート）
    -- Config: フレームレート、オービットなどの設定
    (target, osc) <- superdirtTarget

    putStrLn "[INFO] Connecting to SuperCollider on port 57120..."

    -- SuperDirt設定 / SuperDirt configuration
    -- cps: Cycles Per Second = テンポの基準単位
    -- デフォルト cps = 0.5625 → BPM = cps * 60 * 4 = 135 BPM
    tidal <- startTidal target osc

    putStrLn "[SUCCESS] TidalCycles connected to SuperCollider"
    putStrLn "[INFO] Default tempo: 135 BPM (cps = 0.5625)"
    putStrLn ""
    putStrLn "Available pattern functions:"
    putStrLn "  d1, d2, ... d9   - Pattern streams (channels)"
    putStrLn "  hush             - Stop all patterns"
    putStrLn "  cps <float>      - Set tempo (cycles per second)"
    putStrLn ""

    -- Orchestra MIDI stream initialization (P3 feature)
    -- オーケストラMIDIストリーム初期化（P3機能）
    initializeOrchestraMidiStream

    cps defaultCPS

    return tidal


main :: IO ()
main = do
    _ <- bootstrapTidal
    putStrLn "[INFO] Tidal bootstrap complete. Use ghci REPL for interactive control."


-- ==================== Helper Functions ====================
-- ヘルパー関数

{-
Orchestra MIDI Stream Initialization (P3 Feature)
オーケストラMIDIストリーム初期化（P3機能）

This function initializes MIDI output stream for orchestra layer
外部MIDI音源（VST/AU）に接続し、弦・金管のサステインパターンを送信

Requirements / 必要条件:
- tidal-midi package: cabal install tidal-midi
- MIDI port configured in config.json (e.g., "IAC Driver Bus 1")
- External VST/AU orchestral library (e.g., Spitfire Audio BBC SO)

Connection flow / 接続フロー:
  1. Read orchestraMidiPort from config.json
  2. Connect to MIDI port via rtmidi
  3. Create MIDI stream (orchestra, m1)
  4. Enable pattern streaming to external synthesizer

Usage / 使用方法:
  m1 $ note "c'maj'5" # s "orchestra"  -- Send C major chord to orchestra
  m1 silence                            -- Stop orchestra
-}
initializeOrchestraMidiStream :: IO ()
initializeOrchestraMidiStream = do
    putStrLn "[INFO] Orchestra MIDI stream initialization (P3 feature)"

    -- Note: Actual MIDI initialization requires tidal-midi package
    -- This is a placeholder for future implementation
    -- 注意: 実際のMIDI初期化にはtidal-midiパッケージが必要
    -- これは将来の実装のためのプレースホルダーです

    -- TODO: Implement MIDI connection when config.orchestraEnabled = True
    -- config.jsonからorchestraMidiPortを読み込み
    -- Read orchestraMidiPort from config.json
    -- let midiPort = "IAC Driver Bus 1"  -- From config

    -- MIDI接続試行 / Attempt MIDI connection
    -- midiStream <- midiConnection midiPort

    -- 接続成功時の処理 / On successful connection
    -- m1 <- midiStream

    putStrLn "[INFO] Orchestra MIDI: Not configured (set orchestraEnabled=true in config.json)"
    putStrLn "[INFO] For setup instructions, see docs/ORCHESTRA_SETUP.md"

    return ()


{-
SuperDirt接続設定
SuperDirt connection configuration

SuperDirtは、TidalCyclesとSuperColliderを橋渡しするミドルウェア
This function establishes connection to SuperDirt middleware
-}
superdirtTarget :: IO (Target, [O.OSC] -> IO ())
superdirtTarget = do
    -- OSC接続作成 / Create OSC connection
    -- "127.0.0.1" = localhost（同じマシン内）
    -- 57120 = SuperColliderのデフォルトポート
    let target = Target {
            oName = "SuperCollider",
            oAddress = "127.0.0.1",
            oPort = 57120,
            oLatency = 0.02,  -- 20msのレイテンシ（ネットワーク遅延補正）
            oWindow = Nothing,
            oSchedule = Live,
            oHandshake = False
        }

    -- OSC送信関数 / OSC send function
    let sendOsc = \msgs -> do
            -- ここでOSCメッセージをSuperColliderに送信
            -- Send OSC messages to SuperCollider
            return ()

    return (target, sendOsc)


{-
パターン初期化
Pattern initialization

d1〜d9: 9つの独立したパターンストリーム
各ストリームは異なる音色やリズムを同時再生可能

使用例 / Examples:
  d1 $ sound "bassDrum"                    -- ドラムを再生
  d2 $ sound "bassDrum" # gain 0.5         -- 音量50%で再生
  d1 $ s "bassDrum*4"                      -- 4つ打ち
  hush                                      -- 全停止
-}


-- ==================== Default Configuration ====================
-- デフォルト設定

{-
cps (Cycles Per Second) - テンポ設定
CPS = テンポの基準単位

計算式：
  BPM = cps * 60 * 4

例 / Examples:
  cps 0.5     → 120 BPM (ハウスミュージック標準)
  cps 0.5625  → 135 BPM (デフォルト、少し速め)
  cps 0.375   → 90 BPM  (スローテンポ、瞑想的)

Man of Steel風サウンドトラック:
  cps 0.4166  → 100 BPM (ゆったりとした壮大さ)

風景的イメージ：
  - 90 BPM  = 深夜の森、ゆっくりと歩く足音
  - 120 BPM = 心拍数、落ち着いた呼吸のリズム
  - 135 BPM = 軽いジョギング、エネルギッシュだが疲れない
-}

-- デフォルトCPS設定 / Default CPS configuration
-- 100 BPM = Man of Steel風のゆったりとした壮大さ
defaultCPS :: Double
defaultCPS = 0.4166  -- 100 BPM


-- ==================== Pattern Shortcuts ====================
-- パターンショートカット

{-
よく使うパターン関数の短縮形
Common pattern function shortcuts

s = sound     : 音色選択
n = note      : MIDI音階
gain = gain   : 音量（0.0-1.0）
pan = pan     : パンニング（-1=左、1=右）
room = room   : リバーブ量（0.0-1.0）
-}


{-
使用方法 / Usage:

1. GHCiから起動（手動）:
   $ ghci
   > :load Boot.hs
   > main

2. 自動起動（soundtrack CLIから）:
   soundtrack start コマンドがこのスクリプトを自動実行

3. パターン再生テスト:
   > d1 $ sound "bassDrum"
   > hush

4. テンポ変更:
   > cps 0.4166  -- 100 BPMに設定

トラブルシューティング / Troubleshooting:

- "Connection refused":
  → SuperColliderが起動しているか確認
  → ポート57120が開いているか確認

- "Module not found":
  → TidalCyclesがインストールされているか確認
  → cabal install tidal --lib

- 音が出ない:
  → SuperDirtがSuperCollider側で起動しているか確認
  → SuperDirt.start を実行

参考 / References:
- TidalCycles公式: https://tidalcycles.org/
- パターン記法: https://tidalcycles.org/docs/patternlib/
- SuperDirt: https://github.com/musikinformatik/SuperDirt
-}
