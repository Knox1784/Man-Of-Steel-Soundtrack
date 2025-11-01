/*
Man of Steel Soundtrack - SynthDef Definitions
SuperCollider SynthDef定義

このファイルは、音源生成のためのSynthDef（シンセサイザー定義）を提供します：
1. BassDrum: 低域ドラム（40-80Hz）- Man of Steelの推進力を生み出す心臓部
2. HallReverb: 巨大ホール残響（T60=6-10秒）- 大聖堂のような壮大な空間感

音響設計の哲学：
- 低域重視: 40-80Hzの超低域でサブウーファーを震わせる物理的な圧力感
- 長時間残響: T60=8秒で音が完全に消えるまで大聖堂の中で響き続けるような持続感
- 控えめな音量: -14dBで作業の邪魔にならず、意識の奥底で支える存在感

風景的イメージ：
BassDrum = 遠い山脈の向こうで雷鳴が轟く瞬間、地面が微かに震える感覚
HallReverb = 巨大な石造りの大聖堂、天井高50メートルの空間で音が永遠に漂うような神聖さ
*/

(
// ==================== BassDrum SynthDef ====================
// 低域ドラムSynthDef（40-80Hz）

SynthDef(\bassDrum, {
	// 引数定義 / Argument definitions
	arg
		// 基本パラメータ / Basic parameters
		freq = 60,           // 周波数（Hz）: 60Hz = 深い低音の中心（人間の心拍数に近い落ち着き）
		amp = 0.5,           // 振幅: 0.5 = 控えめだが存在感のある音量
		pan = 0,             // パン（-1=左, 0=中央, 1=右）

		// エンベロープパラメータ / Envelope parameters
		attack = 0.01,       // アタックタイム（秒）: 0.01秒 = 瞬間的な立ち上がり、雷のような鋭さ
		decay = 0.5,         // ディケイタイム（秒）: 0.5秒 = 音が半分になるまでの時間、遠雷が消えていく余韻
		sustain = 0,         // サステインレベル: 0 = 打撃音なので持続なし
		release = 0.3,       // リリースタイム（秒）: 0.3秒 = 完全に消えるまでのフェードアウト

		// 音色調整 / Timbre adjustment
		click = 1,           // クリック音の強さ: 1 = 打撃の瞬間のアタック感
		out = 0;             // 出力バス: 0 = メインステレオ出力

	var sig, env, clickEnv;

	// エンベロープ生成 / Envelope generation
	// ADSR: Attack-Decay-Sustain-Release
	// 形状: 瞬間的に立ち上がり、0.5秒で減衰、その後0.3秒でゼロへフェード
	env = EnvGen.kr(
		Env.adsr(attack, decay, sustain, release),
		gate: 1,
		doneAction: Done.freeSelf  // エンベロープ完了後に自動的にSynthを解放（メモリリーク防止）
	);

	// クリックエンベロープ（アタックの鋭さ） / Click envelope (attack sharpness)
	// 0.005秒で急激に立ち上がり、0.01秒で消える短いパルス
	// 風景: バスドラムのビーターが皮に当たる瞬間の「パン！」という鋭い音
	clickEnv = EnvGen.kr(
		Env.perc(0.005, 0.01),
		doneAction: Done.none
	);

	// 音源生成 / Sound generation
	// SinOsc: 純粋な正弦波（倍音なし）で深く透明な低域を生成
	// freq: 基本周波数60Hz
	// freq * 0.5: 1オクターブ下の30Hz（サブベース、体で感じる振動）
	sig = SinOsc.ar([freq, freq * 0.5]).sum;  // 2つの正弦波を合成

	// クリック音追加（打撃感） / Add click (percussive attack)
	// LPF: ローパスフィルター、2000Hz以下のみ通過（高域ノイズを除去）
	// WhiteNoise: ホワイトノイズで打撃の瞬間の「パチッ」という質感
	sig = sig + (LPF.ar(WhiteNoise.ar(click), 2000) * clickEnv);

	// エンベロープ適用 / Apply envelope
	sig = sig * env * amp;

	// パンニング / Panning
	// Pan2: ステレオパンニング（-1=左、0=中央、1=右）
	sig = Pan2.ar(sig, pan);

	// 出力 / Output
	// ReplaceOut: 指定されたバスに出力（既存の信号を置き換え）
	Out.ar(out, sig);
}).add;

"[SUCCESS] SynthDef \\bassDrum loaded".postln;
"  → Frequency range: 30-60 Hz (sub-bass + fundamental)".postln;
"  → Envelope: Attack 0.01s, Decay 0.5s, Release 0.3s".postln;
"  → Sonic landscape: 遠い山脈の向こうで雷鳴が轟く、地面が微かに震える感覚".postln;


// ==================== Hall Reverb SynthDef ====================
// 巨大ホール残響SynthDef（JPverb使用）

SynthDef(\hallReverb, {
	// 引数定義 / Argument definitions
	arg
		in = 0,              // 入力バス: 0 = メイン入力
		out = 0,             // 出力バス: 0 = メイン出力
		mix = 0.3,           // ドライ/ウェットミックス: 0.3 = ドライ70%、ウェット30%（残響控えめ）
		roomSize = 0.95,     // 部屋サイズ: 0.95 = 巨大ホール（大聖堂クラス）
		reverbTime = 8.0,    // T60残響時間（秒）: 8秒 = 音が60dB減衰するまでの時間
		damping = 0.5,       // 高域減衰: 0.5 = 自然な空気吸収（高音が先に消える物理的リアリズム）
		lowpassFreq = 200;   // ローパスフィルター周波数（Hz）: 200Hz = 低域のみ残響（濁り防止）

	var sig, wet, dry;

	// 入力信号読み込み / Read input signal
	sig = In.ar(in, 2);  // 2チャンネル（ステレオ）

	// ドライ信号（残響なし） / Dry signal (no reverb)
	dry = sig;

	// JPverb残響処理 / JPverb reverb processing
	// JPverb: 高品質なアルゴリズミックリバーブ（大聖堂のような自然な響き）
	// t60: T60残響時間（60dB減衰時間）
	// size: 空間サイズ（0.95 = 非常に大きな空間）
	// damp: 高域減衰（0.5 = 自然な空気吸収）
	//
	// 風景的イメージ：
	// T60=8秒 = ヨーロッパの大聖堂、天井高50m、石造りの壁で音が永遠に反射し続ける
	// size=0.95 = サッカー場3つ分の広さ、音が壁に到達するまで数秒かかる遠大さ
	wet = JPverb.ar(
		sig,
		t60: reverbTime,
		damp: damping,
		size: roomSize,
		earlyDiff: 0.707,    // 初期反射の拡散: 0.707 = 適度に拡散（自然な空間感）
		modDepth: 0.1,       // モジュレーション深さ: 0.1 = わずかな揺らぎ（生きた空間）
		modFreq: 2           // モジュレーション周波数: 2Hz = ゆっくりとした空気の流れ
	);

	// ローパスフィルター適用（低域のみ残響） / Apply lowpass filter (reverb only low frequencies)
	// BLowPass: バターワース型ローパスフィルター（滑らかな減衰特性）
	// lowpassFreq=200Hz: 200Hz以下のみ残響処理
	//
	// 理由: 高域（200Hz以上）に残響をかけると音が濁り、集中力を妨げる
	// 低域のみの残響は「遠くで鳴っている感」を演出し、作業の邪魔にならない
	//
	// 風景: 遠い山々にこだまする雷鳴、低い周波数だけが空気を伝わって届く神秘性
	wet = BLowPass.ar(wet, lowpassFreq, 1.0);

	// ドライ/ウェットミックス / Dry/Wet mix
	// mix=0.3: ドライ70%（元の音）+ ウェット30%（残響）
	// 作業用BGMとして控えめに残響を効かせる絶妙なバランス
	sig = (dry * (1 - mix)) + (wet * mix);

	// 出力 / Output
	// ReplaceOut: 残響処理後の信号で元の信号を完全に置き換え
	ReplaceOut.ar(out, sig);
}).add;

"[SUCCESS] SynthDef \\hallReverb loaded".postln;
"  → Reverb Time (T60): 8.0 seconds".postln;
"  → Room Size: 0.95 (cathedral-scale)".postln;
"  → Lowpass Filter: 200 Hz (bass frequencies only)".postln;
"  → Sonic landscape: 巨大な石造りの大聖堂、天井高50mの空間で音が永遠に漂う神聖さ".postln;


// ==================== Master Output Bus ====================
// マスター出力バス設定

// リバーブを常時起動（エフェクトチェーンの最後段）
// この設定により、すべてのドラム音が自動的にリバーブを通過します
s.sync;  // サーバー同期待機

"[INFO] Starting master reverb bus...".postln;

// グローバルリバーブSynthを起動（ID: 1000で固定、停止時に参照可能）
~masterReverb = Synth(\hallReverb, [
	\in, 0,           // メイン入力
	\out, 0,          // メイン出力
	\mix, 0.3,        // 30%ウェット
	\roomSize, 0.95,
	\reverbTime, 8.0,
	\damping, 0.5,
	\lowpassFreq, 200
], addAction: \addToTail);  // エフェクトチェーンの最後に追加

"[SUCCESS] Master reverb active (Node ID: ".post;
~masterReverb.nodeID.post;
")".postln;

"[INFO] All SynthDefs ready for TidalCycles patterns".postln;
)

/*
使用方法 / Usage:

1. SynthDefのテスト（手動トリガー）:
   // ドラムを1回鳴らす
   Synth(\bassDrum, [\freq, 60, \amp, 0.5]);

   // より低い音
   Synth(\bassDrum, [\freq, 40, \amp, 0.6]);

   // リバーブパラメータ変更
   ~masterReverb.set(\reverbTime, 10.0);  // より長い残響
   ~masterReverb.set(\mix, 0.5);          // より強い残響

2. TidalCyclesから使用（自動）:
   TidalCyclesのパターンが自動的にこれらのSynthDefを呼び出します

パラメータ調整ガイド / Parameter tuning guide:

BassDrum:
- freq: 40-80 Hz（40=より重い、80=より明瞭）
- attack: 0.005-0.02秒（短い=鋭い、長い=柔らかい）
- decay: 0.3-1.0秒（短い=タイト、長い=余韻長い）

HallReverb:
- reverbTime: 6-10秒（短い=よりタイト、長い=より壮大）
- roomSize: 0.8-0.98（小さい=部屋、大きい=大聖堂）
- lowpassFreq: 150-300Hz（低い=より暗い、高い=より明るい）
- mix: 0.2-0.4（低い=ドライ、高い=ウェット）

音響設計の意図 / Acoustic design intent:

このSynthDefは、Hans ZimmerのMan of Steelサウンドトラックの特徴を再現：
1. 超低域（30-60Hz）: 映画館のサブウーファーで感じる「物理的な圧力」
2. 長時間残響（T60=8秒）: 教会音楽のような神聖さと壮大さ
3. 低域のみ残響（200Hz以下）: 高域の濁りを避け、集中力を維持
4. 控えめな音量: 作業の邪魔にならず、意識の奥底で支える存在感

参考文献 / References:
- JPverb UGen: https://doc.sccode.org/Classes/JPverb.html
- エンベロープ設計: https://doc.sccode.org/Classes/Env.html
- Hans Zimmer "Man of Steel" analysis: https://www.soundonsound.com/
*/
