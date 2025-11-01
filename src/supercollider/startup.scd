/*
Man of Steel Soundtrack - SuperCollider Startup Script
SuperCollider 起動スクリプト

このスクリプトは、SuperColliderサーバーを起動し、オーディオデバイスを設定します。
soundtrack start コマンドから自動的に実行されます。

音響設定の意味：
- サーバー起動: オーディオエンジンを初期化
- バッファサイズ 512samples: 約12msのレイテンシ（リアルタイム処理に適した値）
- サンプリングレート 48000Hz: 放送業界標準、高品質な音響
- 出力チャンネル数: ステレオ（2ch）

風景的イメージ：
バッファサイズ512 = ピアノの鍵盤を押してから音が聞こえるまでの遅延が人間には感じられない程度（12ms）
サンプリングレート48000Hz = CDの1.09倍の解像度、繊細な残響の尾まで美しく再現
*/

(
// ==================== Server Configuration ====================
// サーバー設定

s.waitForBoot({
	"[INFO] SuperCollider server booting...".postln;

	// オーディオデバイス設定 / Audio device configuration
	// macOSの場合、通常はCoreAudioが自動選択されます
	// s.options.device = "Built-in Output";  // 特定デバイスを指定する場合

	// バッファサイズ設定 / Buffer size configuration
	// 512 samples @ 48kHz = 10.67ms latency
	// より低レイテンシが必要な場合は256、より安定性が必要な場合は1024
	s.options.blockSize = 512;

	// サンプリングレート / Sample rate
	// 48000Hz = 放送業界標準、高品質
	// 44100Hz = CD品質（よりCPU効率的）
	// 96000Hz = ハイレゾ音質（より高負荷）
	s.options.sampleRate = 48000;

	// 出力チャンネル数 / Number of output channels
	// 2 = ステレオ（左右）
	s.options.numOutputBusChannels = 2;

	// 入力チャンネル数 / Number of input channels
	// 0 = 入力不要（このシステムは音源生成のみ）
	s.options.numInputBusChannels = 0;

	// メモリ割り当て / Memory allocation
	// 8192 * 16KB = 約128MB（リアルタイムメモリ）
	// 残響処理のための十分なメモリを確保
	s.options.memSize = 8192 * 16;

	// オーディオバッファ数 / Number of audio buffers
	// 1024 = 大量のサンプル読み込みに対応（オーケストラレイヤー用）
	s.options.numBuffers = 1024;

	// サーバー起動完了待機 / Wait for server boot
	s.sync;

	"[SUCCESS] SuperCollider server started successfully".postln;
	"[INFO] Sample Rate: ".post; s.sampleRate.postln;
	"[INFO] Output Channels: ".post; s.options.numOutputBusChannels.postln;
	"[INFO] Block Size: ".post; s.options.blockSize.postln;

	// SynthDefファイルを読み込み / Load SynthDef file
	("[INFO] Loading SynthDefs from: " ++ (thisProcess.nowExecutingPath.dirname +/+ "synthdefs.scd")).postln;
	(thisProcess.nowExecutingPath.dirname +/+ "synthdefs.scd").load;

		// OSCハンドラを読み込み / Load OSC handlers
		("[INFO] Loading OSC handlers from: " ++ (thisProcess.nowExecutingPath.dirname +/+ "osc_handlers.scd")).postln;
		(thisProcess.nowExecutingPath.dirname +/+ "osc_handlers.scd").load;

		// フォールバック用のグローバル状態を初期化
		~soundtrackState = (
			fallbackEnabled: false,
			fallbackDensity: 0.20,
			fallbackProbability: 0.20,
			fallbackBPM: 100,
			fallbackTask: nil
		);

		// フォールバックタスク（低域ドラム）を起動・停止するユーティリティ
		~startFallbackLoop = {
			var beatInterval = 60 / (~soundtrackState[\fallbackBPM] * 2);  // 8分音符間隔
			if (~soundtrackState[\fallbackTask].notNil) {
				~soundtrackState[\fallbackTask].stop;
			};

			~soundtrackState[\fallbackTask] = Routine({
				loop {
					var triggerProb;

					if (~soundtrackState[\fallbackEnabled].not) {
						beatInterval.wait;
						next;
					};

					triggerProb = (~soundtrackState[\fallbackProbability] * ~soundtrackState[\fallbackDensity]).clip(0.01, 0.95);

					if (1.0.rand < triggerProb) {
						var freqChoices = [40, 48, 55, 60, 65];
						var freq = freqChoices.choose;
						Synth(\bassDrum, [
							\freq, freq,
							\amp, 0.55,
							\pan, [-0.2, 0, 0.2].choose
						]);
					};

					beatInterval.wait;
				}
			}).play;
		};

		~stopFallbackLoop = {
			if (~soundtrackState[\fallbackTask].notNil) {
				~soundtrackState[\fallbackTask].stop;
				~soundtrackState[\fallbackTask] = nil;
			};
		};

		~ensureFallbackLoop = {
			if (~soundtrackState[\fallbackTask].isNil) {
				~startFallbackLoop.();
			};
		};

		"[SUCCESS] Man of Steel Soundtrack - SuperCollider ready".postln;
		"[INFO] Waiting for TidalCycles connection on port 57120...".postln;
	});
)

/*
使用方法 / Usage:

1. コマンドラインから起動:
   sclang startup.scd

2. SuperCollider IDEから起動:
   このファイルを開き、Cmd+Enter（macOS）で全体を評価

3. 自動起動（soundtrack CLIから）:
   soundtrack start コマンドが自動的にこのスクリプトを実行

トラブルシューティング / Troubleshooting:

- エラー "Server failed to start":
  → s.options.device を明示的に設定してください
  → ServerOptions.devices でデバイス一覧を確認

- 音が出ない:
  → システム音量とSuperColliderの出力レベルを確認
  → s.volume = 0.8; でマスター音量調整

- CPU使用率が高すぎる:
  → s.options.blockSize を 1024 に増やしてレイテンシを許容
  → s.options.sampleRate を 44100 に下げて負荷軽減

参考 / References:
- SuperCollider公式ドキュメント: https://doc.sccode.org/Classes/ServerOptions.html
- TidalCycles統合ガイド: https://tidalcycles.org/docs/
*/
