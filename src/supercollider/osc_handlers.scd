/*
Man of Steel Soundtrack - OSC Message Handlers
OSCメッセージハンドラ

このファイルは、Python CLIからSuperColliderへのOSC（Open Sound Control）メッセージを受信し、
リアルタイムにパラメータを変更する機能を提供します。

OSC通信の仕組み：
Python CLI (スケジューラ) → OSC Message → SuperCollider (このファイル) → パラメータ変更

受信するメッセージ：
1. /density <float>            : ドラム密度（フォールバック用）
2. /drumProbability <float>    : ドラム発生確率（フォールバック用）
3. /reverbTime <float>         : 残響時間T60（秒）
4. /volume <float>             : 音量（dB）
5. /mix <float>                : リバーブミックス（0-1）
6. /lowpassCutoff <float>      : リバーブのローパスカットオフ
7. /fallback/enable <int>      : フォールバックドラム有効/無効
8. /orchestra <int>            : オーケストラレイヤー有効化（0=無効、1=有効）
9. /polymeter <float>          : ポリメータ確率（TidalCycles側で処理）
10. /ping                      : ヘルスチェック

風景的イメージ：
OSC = 指揮者が楽団に合図を送る瞬間、音楽が徐々に変化していく有機的な流れ
*/

(
// ==================== OSC Responder Setup ====================
// OSCレスポンダーセットアップ

"[INFO] Setting up OSC message handlers...".postln;

// OSC受信ポート: 57120（SuperColliderデフォルト）
// Python CLIは 127.0.0.1:57120 にメッセージを送信します
NetAddr.langPort.postln;  // 現在のポート番号を表示

// ==================== /reverbTime Handler ====================
// 残響時間変更ハンドラ

OSCdef(\reverbTimeHandler, {
	arg msg, time, addr, recvPort;
	var newReverbTime = msg[1];  // OSCメッセージの第1引数

	"[OSC] Received /reverbTime: ".post; newReverbTime.postln;

	// パラメータバリデーション / Parameter validation
	// T60残響時間: 2-15秒（推奨: 6-10秒）
	if (newReverbTime < 2 or: { newReverbTime > 15 }) {
		"[WARNING] reverbTime out of range (2-15 seconds), clamping...".postln;
		newReverbTime = newReverbTime.clip(2, 15);
	};

	// マスターリバーブSynthのパラメータ更新 / Update master reverb Synth
	if (~masterReverb.notNil) {
		~masterReverb.set(\reverbTime, newReverbTime);
		"[SUCCESS] Reverb time updated to: ".post; newReverbTime.post; " seconds".postln;

		// 風景的フィードバック / Landscape feedback
		case
			{ newReverbTime < 6 } {
				"  → Sonic landscape: 中規模なコンサートホール、明瞭で引き締まった響き".postln;
			}
			{ newReverbTime >= 6 and: { newReverbTime <= 10 }} {
				"  → Sonic landscape: 巨大な石造りの大聖堂、永遠に漂う神聖な空間感".postln;
			}
			{ newReverbTime > 10 } {
				"  → Sonic landscape: 洞窟の奥深く、音が果てしなく反射し続ける神秘性".postln;
			};
	} {
		"[ERROR] Master reverb Synth not found".postln;
	};
}, '/reverbTime');


// ==================== /volume Handler ====================
// 音量変更ハンドラ

OSCdef(\volumeHandler, {
	arg msg, time, addr, recvPort;
	var newVolumeDb = msg[1];  // OSCメッセージの第1引数（dB）
	var newVolumeAmp;

	"[OSC] Received /volume: ".post; newVolumeDb.post; " dB".postln;

	// パラメータバリデーション / Parameter validation
	// 音量: -60dB〜0dB（推奨: -18〜-10dB）
	if (newVolumeDb < -60 or: { newVolumeDb > 0 }) {
		"[WARNING] volume out of range (-60 to 0 dB), clamping...".postln;
		newVolumeDb = newVolumeDb.clip(-60, 0);
	};

	// dB → 振幅変換 / dB to amplitude conversion
	// 0dB = 1.0, -6dB ≈ 0.5, -12dB ≈ 0.25
	newVolumeAmp = newVolumeDb.dbamp;

	// サーバー全体の音量を設定 / Set server master volume
	s.volume = newVolumeDb;

	"[SUCCESS] Volume updated to: ".post; newVolumeDb.post; " dB (amp: ".post; newVolumeAmp.post; ")".postln;

	// 風景的フィードバック / Landscape feedback
	case
		{ newVolumeDb < -18 } {
			"  → Sonic landscape: 遠い山々からかすかに聞こえる微かなこだま".postln;
		}
		{ newVolumeDb >= -18 and: { newVolumeDb <= -10 }} {
			"  → Sonic landscape: 作業の奥底で支える心地よい存在感".postln;
		}
		{ newVolumeDb > -10 } {
			"  → Sonic landscape: より明瞭で力強い音、集中を妨げる可能性あり".postln;
		};
}, '/volume');


// ==================== /mix Handler ====================
// ドライ/ウェットミックス変更ハンドラ

OSCdef(\mixHandler, {
	arg msg, time, addr, recvPort;
	var newMix = msg[1];  // OSCメッセージの第1引数（0.0-1.0）

	"[OSC] Received /mix: ".post; newMix.postln;

	// パラメータバリデーション / Parameter validation
	// ミックス比率: 0.0-1.0（推奨: 0.2-0.4）
	if (newMix < 0 or: { newMix > 1 }) {
		"[WARNING] mix out of range (0.0-1.0), clamping...".postln;
		newMix = newMix.clip(0, 1);
	};

	// マスターリバーブのミックス比率更新 / Update master reverb mix
	if (~masterReverb.notNil) {
		~masterReverb.set(\mix, newMix);
		"[SUCCESS] Reverb mix updated to: ".post; (newMix * 100).round(0.1).post; "%".postln;

		// 風景的フィードバック / Landscape feedback
		case
			{ newMix < 0.3 } {
				"  → Sonic landscape: ドライで直接的な音、残響は遠くの背景".postln;
			}
			{ newMix >= 0.3 and: { newMix <= 0.5 }} {
				"  → Sonic landscape: ドライと残響の絶妙なバランス、空間の中で音楽が漂う".postln;
			}
			{ newMix > 0.5 } {
				"  → Sonic landscape: 深い残響に包まれた夢幻的な音世界".postln;
			};
	} {
		"[ERROR] Master reverb Synth not found".postln;
	};
}, '/mix');


// ==================== /lowpassCutoff Handler ====================
// リバーブ用ローパスカットオフ変更

OSCdef(\lowpassHandler, {
	arg msg, time, addr, recvPort;
	var cutoff = msg[1];

	"[OSC] Received /lowpassCutoff: ".post; cutoff.postln;

	if (~masterReverb.notNil) {
		cutoff = cutoff.clip(100, 500);
		~masterReverb.set(\lowpassFreq, cutoff);
		"[SUCCESS] Lowpass cutoff updated to: ".post; cutoff.postln;
	} {
		"[ERROR] Master reverb Synth not found".postln;
	};
}, '/lowpassCutoff');


// ==================== /density Handler ====================
// ドラム密度（フォールバック用）を更新

OSCdef(\densityHandler, {
	arg msg, time, addr, recvPort;
	var density = msg[1];

	"[OSC] Received /density: ".post; density.postln;

	if (~soundtrackState.notNil) {
		density = density.clip(0.05, 0.90);
		~soundtrackState[\fallbackDensity] = density;
		"  → Fallback density updated (probabilistic pulse breathing)".postln;
	};
}, '/density');


// ==================== /drumProbability Handler ====================
// ドラム発生確率（フォールバック用）を更新

OSCdef(\drumProbHandler, {
	arg msg, time, addr, recvPort;
	var prob = msg[1];

	"[OSC] Received /drumProbability: ".post; prob.postln;

	if (~soundtrackState.notNil) {
		prob = prob.clip(0.05, 0.95);
		~soundtrackState[\fallbackProbability] = prob;
		"  → Fallback probability updated (quiet vs. energetic balance)".postln;
	};
}, '/drumProbability');


// ==================== /fallback Handler ====================
// フォールバック・ループの有効化

OSCdef(\fallbackHandler, {
	arg msg, time, addr, recvPort;
	var flag = msg[1];

	"[OSC] Received /fallback/enable: ".post; flag.postln;

	if (~soundtrackState.isNil) { ^nil };

	if (flag == 1) {
		~soundtrackState[\fallbackEnabled] = true;
		~ensureFallbackLoop.();
		"[INFO] SuperCollider fallback loop enabled (basic drum continues)".postln;
	} {
		~soundtrackState[\fallbackEnabled] = false;
		~stopFallbackLoop.();
		"[INFO] SuperCollider fallback loop disabled".postln;
	};
}, '/fallback/enable');


// ==================== /orchestra Handler ====================
// オーケストラレイヤー有効化ハンドラ（P3機能）

OSCdef(\orchestraHandler, {
	arg msg, time, addr, recvPort;
	var orchestraEnabled = msg[1];  // 0 or 1

	"[OSC] Received /orchestra: ".post; orchestraEnabled.postln;

	if (orchestraEnabled == 1) {
		"[INFO] Orchestra layer enabled (P3 feature)".postln;
		"  → MIDI output will be activated via TidalCycles".postln;
	} {
		"[INFO] Orchestra layer disabled".postln;
	};

	// Note: オーケストラレイヤーはTidalCycles側でMIDI出力を制御するため、
	// SuperCollider側では通知のみを行う
}, '/orchestra');


// ==================== /polymeter Handler ====================
// ポリメータ確率（フォールバックではログのみ）

OSCdef(\polymeterHandler, {
	arg msg, time, addr, recvPort;
	var prob = msg[1];
	"[OSC] Received /polymeter: ".post; prob.postln;
	"  → Delegated to TidalCycles engine (SuperCollider logs only)".postln;
}, '/polymeter');


// ==================== /ping Handler (Health Check) ====================
// Pingハンドラ（ヘルスチェック用）

OSCdef(\pingHandler, {
	arg msg, time, addr, recvPort;

	"[OSC] Received /ping from ".post; addr.postln;

	// Pongレスポンスを送信 / Send pong response
	addr.sendMsg('/pong', "SuperCollider ready");

	"[SUCCESS] Sent /pong response".postln;
}, '/ping');


// ==================== Status Display ====================
// ステータス表示

"".postln;
"[SUCCESS] OSC handlers registered successfully".postln;
"".postln;
"Listening on port: ".post; NetAddr.langPort.postln;
"".postln;
"Available OSC messages:".postln;
"  /reverbTime <float>   - Set reverb T60 time (2-15 seconds)".postln;
"  /volume <float>       - Set master volume (-60 to 0 dB)".postln;
"  /mix <float>          - Set reverb mix (0.0-1.0)".postln;
"  /lowpassCutoff <float> - Set reverb lowpass cutoff (100-500 Hz)".postln;
"  /density <float>      - Adjust fallback drum density (0.05-0.9)".postln;
"  /drumProbability <float> - Adjust fallback drum probability (0.05-0.95)".postln;
"  /orchestra <int>      - Enable/disable orchestra layer (0/1)".postln;
"  /fallback/enable <int> - Toggle fallback drum loop (1=enable,0=disable)".postln;
"  /polymeter <float>    - Polymeter probability (forwarded to Tidal)".postln;
"  /ping                 - Health check (responds with /pong)".postln;
"".postln;
"[INFO] SuperCollider is ready to receive OSC messages from Python CLI".postln;
)

/*
使用方法 / Usage:

1. Python CLIから送信（自動）:
   soundtrack start コマンドがビルドフェーズ切り替え時に自動送信

2. 手動テスト（SuperCollider IDE内）:
   // 残響時間を10秒に変更
   NetAddr("127.0.0.1", 57120).sendMsg('/reverbTime', 10.0);

   // 音量を-12dBに変更
   NetAddr("127.0.0.1", 57120).sendMsg('/volume', -12.0);

   // リバーブミックスを50%に変更
   NetAddr("127.0.0.1", 57120).sendMsg('/mix', 0.5);

   // Ping送信（ヘルスチェック）
   NetAddr("127.0.0.1", 57120).sendMsg('/ping');

3. Python python-oscライブラリから送信:
   from pythonosc import udp_client
   client = udp_client.SimpleUDPClient("127.0.0.1", 57120)
   client.send_message("/reverbTime", 8.0)

パラメータ範囲 / Parameter ranges:

/reverbTime:
  - 有効範囲: 2-15秒
  - 推奨範囲: 6-10秒
  - 風景: 6秒=コンサートホール、8秒=大聖堂、10秒=洞窟

/volume:
  - 有効範囲: -60〜0 dB
  - 推奨範囲: -18〜-10 dB
  - 風景: -18dB=遠いこだま、-14dB=快適な存在感、-10dB=明瞭で力強い

/mix:
  - 有効範囲: 0.0-1.0
  - 推奨範囲: 0.2-0.4
  - 風景: 0.3=絶妙なバランス、0.5=深い残響、0.8=夢幻的

トラブルシューティング / Troubleshooting:

- OSCメッセージが届かない:
  → ファイアウォール設定を確認（ポート57120開放）
  → SuperColliderが起動しているか確認
  → NetAddr.langPort で受信ポート番号確認

- パラメータが変更されない:
  → ~masterReverb変数が存在するか確認（synthdefs.scd実行済みか）
  → .set() メソッドの引数名が正しいか確認

- Pongが返ってこない:
  → SuperCollider側のポスト（Post Window）を確認
  → OSCdef登録が完了しているか確認（このファイル実行済みか）

参考 / References:
- OSC仕様: http://opensoundcontrol.org/
- SuperCollider OSCdef: https://doc.sccode.org/Classes/OSCdef.html
- python-osc: https://python-osc.readthedocs.io/
*/
