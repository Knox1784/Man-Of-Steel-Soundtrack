# Troubleshooting Guide - トラブルシューティングガイド

> **Man of Steel Soundtrack Generator** の問題解決ガイド

---

## 📋 目次

1. [インストール関連](#インストール関連)
2. [起動時のエラー](#起動時のエラー)
3. [音が出ない](#音が出ない)
4. [SuperCollider関連](#supercollider関連)
5. [TidalCycles関連](#tidalcycles関連)
6. [Orchestra Layer関連（P3機能）](#orchestra-layer関連p3機能)
7. [パフォーマンス問題](#パフォーマンス問題)
8. [設定ファイル関連](#設定ファイル関連)

---

## インストール関連

### Python依存関係のインストール失敗

**症状**:
```
ERROR: Could not find a version that satisfies the requirement...
```

**対処**:
```bash
# Python 3.8以上を使用しているか確認
python --version

# pipをアップデート
pip install --upgrade pip

# 再インストール
pip install -r requirements.txt
```

### TidalCyclesがインストールできない

**症状**:
```
cabal: Could not resolve dependencies...
```

**対処**:
```bash
# cabalをアップデート
cabal update

# TidalCyclesを再インストール
cabal install tidal --lib --package-env .

# GHC環境変数を確認
echo $GHC_PACKAGE_PATH
```

### SuperColliderが見つからない

**症状**:
```
[ERROR] SuperCollider not found in PATH
```

**対処**:
```bash
# SuperColliderのインストール確認
which sclang

# PATHに追加（macOS）
export PATH="/Applications/SuperCollider.app/Contents/MacOS:$PATH"

# .zshrc または .bashrc に追加して永続化
echo 'export PATH="/Applications/SuperCollider.app/Contents/MacOS:$PATH"' >> ~/.zshrc
```

---

## 起動時のエラー

### "Config file not found" エラー

**症状**:
```
[ERROR] Config file not found: config.json
```

**対処**:
```bash
# プロジェクトルートにいるか確認
pwd  # Should show: /path/to/Man-Of-Steel-Soundtrack

# config.jsonを作成
cp config.example.json config.json

# または手動作成
echo '{"tempo": 100, "duration": 180}' > config.json
```

### "Soundtrack is already running" エラー

**症状**:
```
[ERROR] Soundtrack is already running (PID: 12345)
```

**対処**:
```bash
# 既存プロセスを停止
soundtrack stop

# または強制終了
kill 12345

# PIDファイルが残っている場合は削除
rm ~/.config/man-of-steel-soundtrack/soundtrack.pid
```

### "Port 57120 already in use" エラー

**症状**:
```
[ERROR] Could not bind to port 57120
```

**原因**: SuperColliderが既に起動している、または別のアプリがポート使用中

**対処**:
```bash
# ポート使用状況を確認
lsof -i :57120

# SuperColliderプロセスを終了
killall sclang scsynth

# 再起動
soundtrack start
```

---

## 音が出ない

### SuperColliderから音が出ない

**確認項目**:

1. **Audio出力デバイスが正しいか**
   ```supercollider
   // SuperCollider IDEで実行
   Server.default.options.outDevice;  // 現在の出力デバイス
   ServerOptions.devices;             // 利用可能なデバイス一覧

   // 出力デバイスを変更
   Server.default.options.outDevice = "Built-in Output";
   Server.default.reboot;
   ```

2. **SuperColliderのボリュームが0になっていないか**
   ```supercollider
   // ボリュームを確認
   s.volume.volume;  // 現在のボリューム（dB）

   // ボリュームを上げる
   s.volume = 0;  // 0dB (unity gain)
   ```

3. **SuperDirtが起動しているか**
   ```supercollider
   // SuperDirt起動確認
   ~dirt.postln;  // nilでない場合は起動済み

   // 起動していない場合
   SuperDirt.start;
   ```

4. **macOSのシステム音量が0になっていないか**
   - システム環境設定 → サウンド → 出力音量を確認

### TidalCyclesから音が出ない

**確認項目**:

1. **TidalCyclesがSuperColliderに接続されているか**
   ```haskell
   -- GHCiで実行
   :info tidal  -- ストリームが初期化されているか確認
   ```

2. **パターンが実際に再生されているか**
   ```haskell
   -- テスト再生
   d1 $ sound "bassDrum"

   -- 音が出ない場合、SuperCollider側でログ確認
   -- SuperCollider IDE → Post window
   ```

3. **サンプルが存在するか**
   ```haskell
   -- SuperColliderで確認
   ~dirt.soundLibrary.postln;  -- ロード済みサンプル一覧
   ```

---

## SuperCollider関連

### "ERROR: Class 'SuperDirt' not defined"

**症状**:
```
ERROR: Class 'SuperDirt' not defined
```

**原因**: SuperDirtがインストールされていない、またはQuarkパスが正しくない

**対処**:
```supercollider
// SuperCollider IDEで実行
Quarks.install("SuperDirt");

// 再起動
Server.default.reboot;

// SuperDirt起動
SuperDirt.start;
```

### "FAILURE IN SERVER /n_set Node not found"

**症状**:
```
FAILURE IN SERVER /n_set Node 1000 not found
```

**原因**: SuperDirtノードが起動していない、または既に解放されている

**対処**:
```supercollider
// SuperColliderを再起動
Server.default.reboot;

// SuperDirt再起動
~dirt.stop;
~dirt = SuperDirt(2, s);
~dirt.start(57120, [0, 0]);
```

### Audio dropouts（音飛び）

**症状**: 音が途切れる、ノイズが入る

**対処**:

1. **Buffer sizeを増やす**
   ```supercollider
   Server.default.options.blockSize = 128;  // デフォルト64
   Server.default.options.numBuffers = 2048;  // デフォルト1024
   Server.default.reboot;
   ```

2. **メモリを増やす**
   ```supercollider
   Server.default.options.memSize = 8192 * 16;  // デフォルト8192
   Server.default.reboot;
   ```

3. **CPU負荷を下げる**
   - 他のアプリケーションを終了
   - オーケストラレイヤーを無効化（後述）

---

## TidalCycles関連

### "Module 'Sound.Tidal.Context' not found"

**症状**:
```
<no location info>: error:
    Could not find module 'Sound.Tidal.Context'
```

**対処**:
```bash
# TidalCyclesを再インストール
cabal install tidal --lib --package-env .

# GHCパッケージ環境を確認
cat .ghc.environment.*

# 環境変数を設定
export GHC_PACKAGE_PATH=$(ls -d ~/.cabal/store/ghc-*/tidal-*/lib | tail -1)
```

### "Connection refused" エラー

**症状**:
```
*** Exception: Network.Socket.connect: <socket: 11>: does not exist (Connection refused)
```

**原因**: SuperColliderが起動していない、またはポート57120が閉じている

**対処**:
```bash
# SuperColliderが起動しているか確認
ps aux | grep sclang

# 起動していない場合
soundtrack start  # 自動的にSuperColliderを起動

# またはSuperCollider IDEで手動起動
# SuperCollider IDE → Language → Boot Server
```

### Patternが更新されない

**症状**: コードを変更してもパターンが変わらない

**対処**:
```haskell
-- 一旦停止
hush

-- パターンを再実行
d1 $ sound "bassDrum*4"

-- それでもダメな場合、TidalCyclesを再起動
-- GHCiを終了して再起動
```

---

## Orchestra Layer関連（P3機能）

### MIDI port not found エラー

**症状**:
```
[WARNING] MIDI port 'IAC Driver Bus 1' not found.
```

**対処**:

1. **IAC Driverを有効化**
   - `/Applications/Utilities/Audio MIDI Setup.app` を開く
   - Window → Show MIDI Studio
   - "IAC Driver" をダブルクリック
   - "Device is online" にチェック

2. **Bus名を確認**
   ```bash
   # 利用可能なMIDIポートを列挙
   python -c "
   import rtmidi
   midi_out = rtmidi.MidiOut()
   for i in range(midi_out.get_port_count()):
       print(midi_out.get_port_name(i))
   "
   ```

3. **config.jsonを更新**
   ```json
   {
     "orchestraMidiPort": "IAC Driver Bus 1"  // 正しいポート名に変更
   }
   ```

### python-rtmidi not installed エラー

**症状**:
```
[WARNING] python-rtmidi not installed. Orchestra layer requires 'pip install python-rtmidi'
```

**対処**:
```bash
# python-rtmidiをインストール
pip install python-rtmidi

# 確認
python -c "import rtmidi; print('OK')"

# 再起動
soundtrack start
```

### オーケストラ音が出ない

**症状**: Orchestra layerが有効だが音が出ない

**確認項目**:

1. **Carlaが起動しているか**
   ```bash
   ps aux | grep carla

   # 起動していない場合
   carla &
   ```

2. **VST/AUプラグインがロードされているか**
   - Carlaを開く
   - プラグインリストに "Strings" と "Brass" が表示されているか確認

3. **MIDI接続が正しいか**
   - Carla → Settings → MIDI Input → "IAC Driver Bus 1" が選択されているか

4. **CarlaのMIDI Activityが点灯するか**
   - TidalCyclesで `d3 $ note "60" # s "orchestra"` を実行
   - CarlaのMIDI Activityインジケーターが点滅するか確認
   - 点滅しない場合はMIDI接続が問題

5. **プラグイン音量が上がっているか**
   - Carla内のプラグインをダブルクリック
   - プラグイン内部の音量フェーダーを確認

### オーケストラ音が大きすぎる/小さすぎる

**対処**:

1. **config.jsonで音量調整**
   ```json
   {
     "orchestraVolume": 0.125  // -18dB（推奨）
   }
   ```

   音量の目安:
   - `0.063` = -24dB（非常に小さい）
   - `0.125` = -18dB（推奨、ドラムより4dB低い）
   - `0.158` = -16dB（Brass推奨）
   - `0.25` = -12dB（やや大きい）

2. **TidalCyclesで動的調整**
   ```haskell
   -- Strings音量を下げる
   d3 $ stringsSustainPattern # gain "0.1"

   -- Brass音量を上げる
   d4 $ brassSostenuPattern # gain "0.2"
   ```

3. **Carla内で調整**
   - プラグインの出力フェーダーで調整

---

## パフォーマンス問題

### CPU使用率が高い（>80%）

**原因**: オーケストラVST/AU音源、または小さすぎるBuffer size

**対処**:

1. **オーケストラレイヤーを無効化**
   ```json
   {
     "orchestraEnabled": false
   }
   ```

2. **Buffer sizeを増やす**
   ```supercollider
   Server.default.options.blockSize = 256;  // デフォルト64
   Server.default.reboot;
   ```

3. **軽量なオーケストラ音源を使用**
   - LABS (Spitfire Audio)：無料、軽量
   - フルオーケストラ音源（BBC SO等）はCPU負荷が高い

4. **Sample rateを下げる**
   ```supercollider
   Server.default.options.sampleRate = 44100;  // デフォルト48000
   Server.default.reboot;
   ```

### メモリ使用量が多い（>2GB）

**原因**: オーケストラ音源のサンプルライブラリがメモリに常駐

**対処**:

1. **Purge Audio EngineのCache**
   - VST/AUプラグイン内で "Purge" ボタンを探す
   - 未使用サンプルをメモリから解放

2. **SuperColliderのメモリを減らす**
   ```supercollider
   Server.default.options.memSize = 8192 * 8;  // デフォルト8192 * 16
   Server.default.reboot;
   ```

3. **オーケストラレイヤーを無効化**
   ```json
   {
     "orchestraEnabled": false
   }
   ```

---

## 設定ファイル関連

### "Invalid config.json" エラー

**症状**:
```
[ERROR] Invalid config.json: Expecting property name enclosed in double quotes
```

**原因**: JSON構文エラー（カンマ忘れ、クォート不足等）

**対処**:

1. **JSONをバリデート**
   ```bash
   # オンラインバリデーター
   cat config.json | pbcopy
   # → https://jsonlint.com/ に貼り付け

   # またはPythonで確認
   python -m json.tool config.json
   ```

2. **よくあるエラー**
   ```json
   // ❌ 間違い: 最後のカンマ
   {
     "tempo": 100,
     "duration": 180,  // ← 不要なカンマ
   }

   // ✅ 正しい
   {
     "tempo": 100,
     "duration": 180
   }
   ```

3. **デフォルト設定に戻す**
   ```bash
   cp config.example.json config.json
   ```

### "Tempo out of range" エラー

**症状**:
```
[ERROR] Tempo must be between 60 and 180 BPM
```

**対処**:
```json
{
  "tempo": 100  // 60-180の範囲内に設定
}
```

推奨テンポ:
- `90 BPM`: スローテンポ、瞑想的
- `100 BPM`: Man of Steel風、壮大
- `120 BPM`: 標準的、ハウスミュージック
- `135 BPM`: エネルギッシュ

---

## ログの確認

### soundtrack CLIログ

```bash
# 詳細ログを有効化
soundtrack start --verbose

# ログファイルの場所
~/.config/man-of-steel-soundtrack/soundtrack.log
```

### SuperColliderログ

```supercollider
// Post windowを確認
// SuperCollider IDE → View → Post Window

// ログレベルを上げる
postln("Debug message");
```

### TidalCyclesログ

```bash
# GHCiの起動時ログを確認
ghci -v src/tidal/Boot.hs
```

---

## サポートリソース

### 公式ドキュメント
- [README.md](../README.md) - プロジェクト概要
- [ORCHESTRA_SETUP.md](./ORCHESTRA_SETUP.md) - Orchestra Layer詳細セットアップ
- [ARCHITECTURE.md](./ARCHITECTURE.md) - システムアーキテクチャ

### コミュニティ
- [TidalCycles Forum](https://club.tidalcycles.org/)
- [SuperCollider Users Mailing List](https://www.birmingham.ac.uk/facilities/ea-studios/research/supercollider/mailinglist.aspx)

### Issue報告
プロジェクトのGitHubリポジトリでIssueを作成してください。以下の情報を含めると解決が早まります：

- エラーメッセージ全文
- `soundtrack status` の出力
- OS/バージョン
- Python/GHC/SuperColliderのバージョン
- config.jsonの内容（個人情報は除く）

---

**最終更新**: 2025-10-31
