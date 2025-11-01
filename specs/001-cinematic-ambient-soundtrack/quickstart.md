# Quickstart Guide: Man of Steel風シネマティック・アンビエント音源システム

**Version**: 1.0.0
**Date**: 2025-10-31
**Target**: macOS 12以降、M1またはIntel Core i5以上、8GB RAM以上

## 📋 このガイドについて

このガイドは、音源・サウンドトラック作成が初めての方でも、30分以内にシステムをセットアップして最初の2時間音源を再生できるようにすることを目的としています。

---

## 🎯 ゴール

1. TidalCycles + SuperColliderのインストール
2. Python CLIラッパーのインストール
3. デフォルト設定での初回起動
4. 基本的なパラメータ調整

---

## 📦 必要な依存関係

### 1. Homebrew（パッケージマネージャ）

すでにインストール済みの場合はスキップしてください。

```bash
# Homebrewをインストール
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 2. SuperCollider（音響合成エンジン）

```bash
# Homebrewでインストール
brew install --cask supercollider

# バージョン確認（3.13以降であることを確認）
sclang -v
```

**期待される出力**:
```
SuperCollider 3.13.0
```

### 3. Haskell環境（TidalCycles用）

```bash
# GHCup（Haskell toolchain manager）をインストール
curl --proto '=https' --tlsv1.2 -sSf https://get-ghcup.haskell.org | sh

# シェルを再起動
exec $SHELL

# GHCとCabalのインストール（GHCupが自動で推奨バージョンを提案）
ghcup install ghc 9.4.8
ghcup install cabal 3.10.2.0
ghcup set ghc 9.4.8
```

**確認**:
```bash
ghc --version   # GHC 9.4.8以降
cabal --version # cabal-install 3.10以降
```

### 4. TidalCycles

```bash
# Cabalでインストール
cabal update
cabal install tidal --lib

# SuperCollider拡張（SuperDirt）のインストール
# SuperColliderを起動して以下をペースト:
Quarks.install("SuperDirt")
```

**SuperColliderでの確認**:
```supercollider
// SuperColliderを起動し、以下を実行（Cmd+Enterで1行ずつ評価）
SuperDirt.start
// → "SuperDirt: listening to Tidal on port 57120" と表示されればOK
```

### 5. Python 3.10以降 + pip

```bash
# Pythonインストール
brew install python@3.11

# バージョン確認
python3 --version  # Python 3.11.x
```

---

## 🚀 インストール

### ステップ1: リポジトリのクローン（または配布ファイルの展開）

```bash
cd ~
git clone https://github.com/your-username/man-of-steel-soundtrack.git
cd man-of-steel-soundtrack
```

### ステップ2: Python依存関係のインストール

```bash
# 仮想環境作成（推奨）
python3 -m venv venv
source venv/bin/activate  # macOS/Linux

# 依存関係インストール
pip install -r requirements.txt
```

**requirements.txt の内容**:
```txt
click>=8.1.0
python-osc>=1.8.0
schedule>=1.2.0
psutil>=5.9.0
jsonschema>=4.20.0
```

### ステップ3: CLIコマンドのインストール

```bash
# 開発モードでインストール（編集可能）
pip install -e .
```

**確認**:
```bash
soundtrack --version
# → Man of Steel Soundtrack v1.0.0
```

### ステップ4: 初期設定

```bash
# デフォルト設定ファイルとディレクトリを作成
soundtrack init
```

**出力**:
```
[INFO] Initializing Man of Steel Soundtrack...
[INFO] Creating config directory: /Users/yourname/.config/man-of-steel-soundtrack/
[INFO] Writing default config to config.json
[INFO] Writing default phases to phases.json
[SUCCESS] Initialization complete!

Next steps:
  1. Edit config: vim ~/.config/man-of-steel-soundtrack/config.json
  2. Start soundtrack: soundtrack start
  3. Check status: soundtrack status
```

---

## 🎵 初回起動

### 1. SuperColliderを起動（バックグラウンド）

```bash
# SuperColliderをGUIで起動
open -a SuperCollider

# または、コマンドラインで起動
sclang &
```

SuperColliderのIDEが開いたら、以下をペースト:

```supercollider
(
// SuperDirtを起動（TidalCyclesとの接続）
SuperDirt.start;

// 出力デバイス確認
s.options.device.postln;

// サーバー起動
s.boot;
)
```

### 2. Soundtrackを起動

```bash
# デフォルト設定で起動（フォアグラウンド）
soundtrack start
```

**期待される出力**:
```
[INFO] Loading config from /Users/yourname/.config/man-of-steel-soundtrack/config.json
[INFO] Config validation passed
[INFO] Starting SuperCollider... OK (PID: 12345)
[INFO] Starting TidalCycles... OK
[INFO] Initializing audio patterns... OK
[INFO] Starting build phase scheduler... OK
[SUCCESS] Soundtrack is now playing. Press Ctrl+C to stop, or use 'soundtrack stop'.

Current Phase: Phase 1 - "静かな導入部" (0-30 min)
  Drum Probability: 15%
  Reverb Time: 8.0 seconds
  Volume: -14 dB
```

**音が聴こえるはずです！** 🎉

---

## 🛠️ 基本的な操作

### ステータス確認

```bash
soundtrack status
```

**出力例**:
```
Soundtrack Status
=================
Status:      Running
PID:         12345
Uptime:      15 minutes
Current Phase: Phase 1 - "静かな導入部" (0-30 min)
Next Phase:  Phase 2 - "緩やかな高揚" (in 15 minutes)

Audio Configuration:
  Drum Probability:  20%
  Reverb Time:       8.0 seconds
  Volume:            -14 dB
  Build Speed:       30 minutes/phase
  Orchestra:         Disabled

Performance:
  CPU Usage:         11.2%
  Memory Usage:      345 MB
  Audio Dropouts:    0 (in last 10 min)
```

### 停止

```bash
soundtrack stop
```

---

## ⚙️ 設定のカスタマイズ

### 設定ファイルの編集

```bash
vim ~/.config/man-of-steel-soundtrack/config.json
```

**デフォルト設定**:
```json
{
  "drumProbability": 20,
  "reverbTime": 8,
  "volume": -14,
  "buildSpeed": 30,
  "orchestraEnabled": false
}
```

### カスタマイズ例1: より静かな音源

```json
{
  "drumProbability": 10,
  "reverbTime": 10,
  "volume": -18,
  "buildSpeed": 40,
  "orchestraEnabled": false
}
```

**音の風景**:
- `drumProbability: 10%` → 静かな夜の森に時折響く遠雷のような穏やかさ
- `reverbTime: 10秒` → より巨大な教会のような深い残響
- `volume: -18dB` → さらに控えめな音量
- `buildSpeed: 40分` → より緩やかな長期的変化

### カスタマイズ例2: よりダイナミックな音源

```json
{
  "drumProbability": 30,
  "reverbTime": 6,
  "volume": -10,
  "buildSpeed": 20,
  "orchestraEnabled": false
}
```

**音の風景**:
- `drumProbability: 30%` → 街の遠くで聞こえる工事音のような規則的な鼓動
- `reverbTime: 6秒` → よりタイトで明瞭な空間感
- `volume: -10dB` → より大きな音量（長時間聴取時は注意）
- `buildSpeed: 20分` → より頻繁な音楽的変化

### 設定の検証

```bash
soundtrack validate-config
```

**出力（問題なし）**:
```
[SUCCESS] Config file is valid.

Warnings:
  - drumProbability (30%) is higher than recommended (10-30%). May disturb concentration.
```

---

## 🎼 高度な使い方（オプション）

### バックグラウンドで起動（デーモンモード）

```bash
# バックグラウンドで起動
soundtrack start --daemon

# ステータス確認
soundtrack status

# 停止
soundtrack stop
```

### カスタム設定ファイルの使用

```bash
# カスタム設定で起動
soundtrack start --config ~/my-custom-config.json
```

### リアルタイムステータス監視

```bash
# 10秒ごとに更新
soundtrack status --watch
```

---

## 🐛 トラブルシューティング

### 問題1: 音が出ない

**確認事項**:
1. SuperColliderが起動しているか？
   ```bash
   ps aux | grep sclang
   ```
2. オーディオ出力デバイスが正しいか？
   ```supercollider
   // SuperColliderで確認
   ServerOptions.devices.postln;
   ```
3. ボリュームがミュートになっていないか？

**解決策**:
```bash
# SuperColliderを再起動
killall sclang
open -a SuperCollider
# → SuperDirt.start を再実行

# Soundtrackを再起動
soundtrack stop
soundtrack start
```

### 問題2: CPU使用率が高すぎる（>30%）

**原因**: バッファサイズが小さすぎる、または残響時間が長すぎる

**解決策**:
```json
// config.jsonの"advanced"セクションに追加
{
  ...
  "advanced": {
    "bufferSize": 1024,  // 512 → 1024に増やす
    "lowpassCutoff": 200
  }
}
```

または、残響時間を短縮:
```json
{
  "reverbTime": 6  // 8 → 6に減らす
}
```

### 問題3: "Config file not found"エラー

**原因**: `soundtrack init`が実行されていない

**解決策**:
```bash
soundtrack init
```

### 問題4: TidalCyclesが見つからない

**エラー**:
```
ERROR: TidalCycles not found. Run 'cabal install tidal'
```

**解決策**:
```bash
cabal update
cabal install tidal --lib

# GHCi（Haskellインタプリタ）で確認
ghci
> import Sound.Tidal.Context
> :quit
```

---

## 📚 次のステップ

1. **コードの理解**: `src/`ディレクトリ内のコメントを読む
   - TidalCyclesパターン: `src/tidal/patterns.hs`
   - SuperCollider SynthDef: `src/supercollider/synthdefs.scd`
   - Python CLI: `src/cli/soundtrack.py`

2. **パラメータ実験**: 小さな変更から始めて、音の変化を確認
   - `drumProbability`を5%刻みで調整
   - `reverbTime`を1秒刻みで調整

3. **オーケストラレイヤー（P3）**: 外部音源の統合（上級者向け）
   - Spitfire Audio BBC SOのインストール
   - `orchestraEnabled: true`の設定

4. **コミュニティ**: 質問やフィードバックを共有
   - GitHub Issues: [リンク]
   - Discord: [リンク]

---

## ✅ チェックリスト

最初の起動までに完了すべき項目：

- [ ] Homebrewインストール
- [ ] SuperColliderインストール（3.13以降）
- [ ] Haskell (GHC 9.4+)インストール
- [ ] TidalCyclesインストール
- [ ] Python 3.10以降インストール
- [ ] リポジトリクローン
- [ ] Python依存関係インストール（`pip install -r requirements.txt`）
- [ ] CLIインストール（`pip install -e .`）
- [ ] `soundtrack init`実行
- [ ] SuperCollider起動 + SuperDirt.start
- [ ] `soundtrack start`実行 → 音が聴こえる！

---

## 🎉 成功！

おめでとうございます！これで2時間のMan of Steel風シネマティック・アンビエント音源が再生されています。作業に集中してください！

**Tips**:
- 初回は音量を控えめ（-18dB程度）から始めることをお勧めします
- 30分〜1時間ごとに休憩を取り、聴覚疲労を避けてください
- パラメータ調整は少しずつ行い、変化を確認しながら進めてください

**サポート**:
- ドキュメント: [README.md](../README.md)
- よくある質問: [FAQ.md](../FAQ.md)
- Issue報告: [GitHub Issues](https://github.com/your-username/man-of-steel-soundtrack/issues)

---

**Next**: 実装フェーズ（`/speckit.tasks`で詳細タスクリスト生成）
