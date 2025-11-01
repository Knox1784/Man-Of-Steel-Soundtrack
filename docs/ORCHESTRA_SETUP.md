# Orchestra Layer Setup Guide

> **P3 Feature**: 外部MIDI音源（VST/AU）を使用したオーケストラレイヤーのセットアップガイド

---

## 🎻 Orchestra Layerとは

Orchestra Layer（オーケストラレイヤー）は、Man of Steel Soundtrackの上級機能で、外部のオーケストラ音源（VST/AU）を使用して、弦楽器と金管楽器のサステインパターンを追加します。

### 音響設計
- **Strings（弦楽器）**: Phase 1（0分）から開始、C3-G3-D4のオープンフィフス、-18dB
- **Brass（金管楽器）**: Phase 2（40分）から開始、Bb2-F3-C4、-16dB
- **Reverb**: room 0.85-0.9（大ホール残響）
- **Velocity**: pp〜mp（40-60）、背景レイヤーとして控えめに

### 技術スタック
```
TidalCycles (Haskell)
    ↓ MIDI
IAC Driver (macOS virtual MIDI bus)
    ↓ MIDI
Carla VST Host
    ↓ Audio
VST/AU Orchestra Library (e.g., Spitfire Audio BBC SO)
    ↓ Audio
System Audio Output
```

---

## 📋 必要なもの

### ソフトウェア
1. **python-rtmidi**: MIDI通信ライブラリ
2. **IAC Driver**: macOS標準搭載の仮想MIDIバス
3. **Carla**: VST/AUホスト（オプションだが推奨）
4. **VST/AU Orchestra Library**: オーケストラ音源（例: Spitfire Audio BBC Symphony Orchestra）

### ハードウェア
- macOS搭載Mac（IAC Driver対応）
- 十分なCPU/メモリ（オーケストラ音源は重い）

---

## 🚀 セットアップ手順

### Step 1: python-rtmidi のインストール

```bash
pip install python-rtmidi
```

**確認方法**:
```bash
python -c "import rtmidi; print('OK')"
```

### Step 2: IAC Driver の有効化

1. **Audio MIDI Setup を開く**
   ```
   /Applications/Utilities/Audio MIDI Setup.app
   ```

2. **MIDI Studio を表示**
   - メニューバー → Window → Show MIDI Studio
   - または `Cmd + 2`

3. **IAC Driver を有効化**
   - "IAC Driver" アイコンをダブルクリック
   - "Device is online" にチェックを入れる
   - Bus 1 が存在することを確認（なければ追加）

4. **確認**
   - Bus名は通常 "IAC Driver Bus 1"
   - Soundtrackから `enumerate_midi_ports()` で確認可能

### Step 3: VST/AU Orchestra Library のインストール

#### 推奨ライブラリ
- **Spitfire Audio BBC Symphony Orchestra**: プロ品質、有料
- **ProjectSAM Symphobia**: 映画音楽向け、有料
- **Kontakt Orchestra Libraries**: 多数の選択肢、有料
- **LABS (Spitfire Audio)**: 無料、軽量（入門用）

#### インストール手順（LABS例）
1. [Spitfire Audio LABS](https://labs.spitfireaudio.com/) からダウンロード
2. インストーラーを実行（VST/AU両対応）
3. DAW/Carlaでスキャンして認識

### Step 4: Carla VST Host のセットアップ

#### Carlaのインストール
```bash
# Homebrewでインストール（推奨）
brew install carla

# または公式サイトからダウンロード
# https://kx.studio/Applications:Carla
```

#### Carla設定
1. **Carlaを起動**
   ```bash
   carla
   ```

2. **プラグインを追加**
   - "Add Plugin" → VST/AU → "Strings" プラグインを選択
   - 同様に "Brass" プラグインを追加

3. **MIDI入力設定**
   - Carla設定 → MIDI入力 → "IAC Driver Bus 1" を選択

4. **Audio出力設定**
   - Carla設定 → Audio出力 → システムのデフォルト出力

5. **プラグインチャンネル設定**
   - Strings: MIDI Channel 1
   - Brass: MIDI Channel 2

### Step 5: config.json の設定

プロジェクトルートの `config.json` を編集：

```json
{
  "orchestraEnabled": true,
  "orchestraMidiPort": "IAC Driver Bus 1",
  "orchestraVolume": 0.125
}
```

**設定項目**:
- `orchestraEnabled`: オーケストラレイヤーを有効化（true/false）
- `orchestraMidiPort`: MIDI出力ポート名（IAC Driver Bus 1が標準）
- `orchestraVolume`: オーケストラ音量（0.125 = -18dB、推奨値）

### Step 6: 動作確認

#### MIDIポート確認
```bash
soundtrack status
```

出力例:
```
[INFO] Configuration:
  - Orchestra: Enabled (MIDI Port: IAC Driver Bus 1)
```

#### テスト再生
```bash
soundtrack start
```

TidalCyclesコンソールで:
```haskell
-- Strings test (Phase 1から自動再生されますが、手動テストも可能)
d3 $ stringsSustainPattern

-- Brass test (Phase 2から自動再生されますが、手動テストも可能)
d4 $ brassSostenuPattern

-- 停止
hush
```

---

## 🎚️ 音量バランス調整

### 推奨バランス
```
Drums (bassDrum):     -14 dB (reference, gain 0.2)
Strings:              -18 dB (4 dB lower, gain 0.125)
Brass:                -16 dB (2 dB lower, gain 0.158)
```

### 調整方法

#### config.json で調整
```json
{
  "orchestraVolume": 0.125  // -18dB
}
```

#### TidalCycles で動的調整
```haskell
-- 音量を下げる
d3 $ stringsSustainPattern # gain "0.1"  -- -20dB

-- 音量を上げる
d3 $ stringsSustainPattern # gain "0.2"  -- -14dB
```

#### VST/AU プラグイン側で調整
- Carla内のプラグイン音量フェーダーで調整
- 推奨: プラグイン音量は80%、TidalCycles側で微調整

---

## 🔧 トラブルシューティング

### MIDI port not found エラー

**症状**:
```
[WARNING] MIDI port 'IAC Driver Bus 1' not found.
```

**原因と対処**:
1. IAC Driverが無効化されている
   - Audio MIDI Setup → IAC Driver → "Device is online" を確認

2. Bus名が違う
   - `soundtrack status` でポート一覧を確認
   - config.json の `orchestraMidiPort` を正しい名前に変更

3. python-rtmidi未インストール
   - `pip install python-rtmidi` を実行

### オーケストラ音が出ない

**確認項目**:
1. **Carlaが起動しているか**
   - Carlaを起動して、プラグインがロードされているか確認

2. **MIDI接続が正しいか**
   - Carla → Settings → MIDI Input → "IAC Driver Bus 1" が選択されているか

3. **Audio出力が正しいか**
   - Carla → Settings → Audio Output → システム出力が選択されているか

4. **VST/AUプラグインが応答しているか**
   - CarlaのMIDI Activityインジケーターが点滅しているか確認
   - プラグイン内部の音量フェーダーが上がっているか確認

5. **TidalCyclesからMIDIが送信されているか**
   - `d3 $ note "60" # s "orchestra"` で単音テスト
   - Carlaでノートオンイベントが見えるか確認

### CPU使用率が高い

**対策**:
1. **軽量なオーケストラ音源を使用**
   - LABS（無料、軽量）を試す
   - フルオーケストラ音源はCPU負荷が高い

2. **Buffer sizeを増やす**
   - Carla → Settings → Buffer size: 512 or 1024

3. **Sample rateを下げる**
   - Carla → Settings → Sample rate: 44100 Hz

4. **オーケストラレイヤーを無効化**
   - config.json: `"orchestraEnabled": false`

### Audio dropouts（音飛び）

**対策**:
1. **Buffer sizeを増やす**
   - Carla → Settings → Buffer size: 1024以上

2. **他のアプリケーションを終了**
   - ブラウザ、動画再生アプリなど

3. **SuperColliderのBlock sizeを増やす**
   - `Server.default.options.blockSize = 128;` (デフォルト64)

---

## 📚 参考リソース

### 公式ドキュメント
- [TidalCycles MIDI Documentation](https://tidalcycles.org/docs/configuration/MIDI/)
- [Carla User Manual](https://kx.studio/Documentation:Manual:Carla)
- [IAC Driver Setup (Apple)](https://support.apple.com/en-us/HT201667)

### オーケストラ音源
- [Spitfire Audio LABS](https://labs.spitfireaudio.com/) - 無料
- [Spitfire Audio BBC SO](https://www.spitfireaudio.com/shop/a-z/bbc-symphony-orchestra/) - 有料、プロ品質
- [ProjectSAM Symphobia](https://projectsam.com/symphobia/) - 映画音楽向け

### コミュニティ
- [TidalCycles Forum](https://club.tidalcycles.org/)
- [Carla Forums](https://kx.studio/Forums)

---

## 💡 Tips & Best Practices

### 1. 段階的にセットアップ
- まず基本ドラムのみで動作確認
- 次にMIDIポート接続を確認
- 最後にVST/AU音源を追加

### 2. 音量は控えめに
- オーケストラは背景レイヤー
- ドラムより-4dB低く設定（strings: -18dB, brass: -16dB）
- 音量はいつでも上げられるが、下げるのは難しい

### 3. CPU負荷に注意
- フルオーケストラ音源はCPU集約的
- 長時間再生（3時間）を考慮してBuffer sizeを大きめに

### 4. リバーブは音源側で
- VST/AU音源内蔵のリバーブを使用
- TidalCycles側の `room` パラメーターは補助的に

### 5. プリセット保存
- Carlaでプロジェクトを保存
- 次回起動時に自動ロード可能

---

**最終更新**: 2025-10-31
