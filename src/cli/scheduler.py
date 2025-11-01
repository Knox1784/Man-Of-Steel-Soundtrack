"""
Build Phase Scheduler - ビルドフェーズスケジューラ
Python schedule + OSC通信でビルドフェーズを自動切り替え

このモジュールは、2時間の音源を3〜4つのフェーズに分割し、
設定された間隔（buildSpeed）でOSCメッセージをSuperColliderに送信して
音響パラメータを段階的に変化させます。

ビルドフェーズの概念：
Phase 1 (0-30分): 「静かな導入部」density=0.15, reverbTime=8秒
Phase 2 (30-60分): 「緩やかな高揚」density=0.25, reverbTime=8秒
Phase 3 (60-120分): 「安定した持続」density=0.20, reverbTime=8秒

2時間経過後、Phase 1に自動ループして無限に繰り返します。

風景的イメージ：
スケジューラ = 太陽の動き、夜明け→昼→夕暮れ→夜と自然に移り変わる光の変化
"""

import json
import time
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta

# OSC communication
from pythonosc import udp_client

# Config management
from .config import CONFIG_DIR, UserConfig


logger = logging.getLogger(__name__)


# ==================== Data Classes ====================
# データクラス

@dataclass
class BuildPhase:
    """
    ビルドフェーズデータクラス

    各フェーズの音響パラメータと時間範囲を定義

    Attributes:
        id: フェーズID（例: "phase-1"）
        description: 説明（例: "静かな導入部"）
        density: ドラム密度（0.0-1.0）
        duration_multiplier: buildSpeedに掛ける倍率（例: 1.0 = buildSpeed分）
        duration_override: 分単位で明示的に指定したい場合の値
        reverb_time: フェーズ固有の残響T60（秒）
        mix: リバーブミックス（0.0-1.0）
        volume_offset: 全体ボリュームに足し込むdB値（例: +2.0で少し高揚）
        orchestraEnabled: オーケストラレイヤー有効化（Phase 3機能）
        start_time/end_time: 自動計算されるタイムスタンプ（秒）

    音響的意味：
        density 0.15 = 5秒に1回程度のドラム、静かな夜の森
        density 0.25 = 3秒に1回程度のドラム、夜明け前の活気
        density 0.20 = 4秒に1回程度のドラム、昼下がりの穏やかさ
    """

    id: str
    description: str
    density: float   # 0.0-1.0
    duration_multiplier: float = 1.0
    duration_override: Optional[float] = None
    reverb_time: Optional[float] = None
    mix: Optional[float] = None
    volume_offset: Optional[float] = None
    orchestraEnabled: bool = False
    start_time: int = 0  # 秒単位
    end_time: int = 0    # 秒単位

    @property
    def duration_minutes(self) -> float:
        """フェーズ継続時間（分）を返す"""
        return (self.end_time - self.start_time) / 60.0

    def to_dict(self) -> Dict[str, Any]:
        """辞書に変換（JSON保存用）"""
        return {
            "id": self.id,
            "description": self.description,
            "density": self.density,
            "durationMultiplier": self.duration_multiplier,
            "durationMinutes": self.duration_override,
            "reverbTime": self.reverb_time,
            "mix": self.mix,
            "volumeOffset": self.volume_offset,
            "orchestraEnabled": self.orchestraEnabled
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BuildPhase':
        """辞書からBuildPhaseインスタンスを作成"""
        duration_override = data.get("durationMinutes") or data.get("duration_minutes")
        # 後方互換: start/end がある場合はオーバーライドとして扱う
        if duration_override is None and "start_time" in data and "end_time" in data:
            duration_override = (data["end_time"] - data["start_time"]) / 60.0

        return cls(
            id=data["id"],
            description=data["description"],
            density=data["density"],
            duration_multiplier=float(data.get("durationMultiplier", data.get("duration_multiplier", 1.0))),
            duration_override=duration_override,
            reverb_time=data.get("reverbTime"),
            mix=data.get("mix"),
            volume_offset=data.get("volumeOffset"),
            orchestraEnabled=data.get("orchestraEnabled", False),
            start_time=data.get("start_time", 0),
            end_time=data.get("end_time", 0)
        )


# ==================== Default Phases ====================
# デフォルトフェーズ定義

DEFAULT_PHASES = [
    BuildPhase(
        id="phase-1",
        description="静かな導入部",
        density=0.15,
        duration_multiplier=1.0,
        orchestraEnabled=False
    ),
    BuildPhase(
        id="phase-2",
        description="緩やかな高揚",
        density=0.25,
        duration_multiplier=1.0,
        orchestraEnabled=False
    ),
    BuildPhase(
        id="phase-3",
        description="安定した持続",
        density=0.20,
        duration_multiplier=2.0,
        orchestraEnabled=False
    )
]


# ==================== Phase Scheduler ====================
# フェーズスケジューラ

class PhaseScheduler:
    """
    ビルドフェーズスケジューラ

    機能:
    1. phases.jsonからフェーズ定義をロード
    2. 現在時刻に基づいて適切なフェーズを判定
    3. フェーズ切り替え時にSuperColliderへOSCメッセージ送信
    4. 2時間経過後、Phase 1に自動ループ

    OSCメッセージ:
        /density <float>: ドラム密度変更
        /reverbTime <float>: 残響時間変更（Phase 2機能）
        /orchestra <int>: オーケストラレイヤー有効化（Phase 3機能）
    """

    def __init__(self, config: UserConfig, osc_host: str = "127.0.0.1", osc_port: int = 57120):
        """
        初期化

        Args:
            osc_host: SuperColliderのホスト（通常はlocalhost）
            osc_port: SuperColliderのOSCポート（デフォルト57120）
        """
        self.config = config
        self.osc_client = udp_client.SimpleUDPClient(osc_host, osc_port)
        self.phases: List[BuildPhase] = []
        self.current_phase_index: int = 0
        self.start_time: Optional[datetime] = None
        self.total_duration: int = 7200  # 2時間（秒）
        reverb_mix = None
        if self.config.advanced and isinstance(self.config.advanced, dict):
            reverb_mix = self.config.advanced.get("reverbMix")
        if reverb_mix is not None:
            try:
                self.default_mix = max(0.0, min(1.0, float(reverb_mix)))
            except (TypeError, ValueError):
                self.default_mix = 0.3
        else:
            self.default_mix = 0.3

        logger.info(f"PhaseScheduler initialized (OSC: {osc_host}:{osc_port})")

    def load_phases(self, phases_file: Optional[Path] = None) -> None:
        """
        フェーズ定義をJSONファイルからロード

        Args:
            phases_file: phases.jsonのパス（省略時はデフォルトパス）
        """
        if phases_file is None:
            phases_file = CONFIG_DIR / "phases.json"

        # ファイルが存在しない場合はデフォルトフェーズを使用
        if not phases_file.exists():
            logger.warning(f"Phases file not found: {phases_file}. Using defaults.")
            self.phases = [BuildPhase.from_dict(phase.to_dict()) for phase in DEFAULT_PHASES]
            self._recalculate_phase_timeline()
            return

        # JSONロード
        try:
            with open(phases_file, 'r', encoding='utf-8') as f:
                phases_data = json.load(f)

            self.phases = [BuildPhase.from_dict(p) for p in phases_data]
            logger.info(f"Loaded {len(self.phases)} phases from {phases_file}")

            self._recalculate_phase_timeline()

            # フェーズ情報表示
            for phase in self.phases:
                logger.info(
                    f"  - {phase.id}: {phase.description} "
                    f"({phase.start_time//60}-{phase.end_time//60} min, "
                    f"density={phase.density})"
                )

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in phases file: {e}. Using defaults.")
            self.phases = [BuildPhase.from_dict(phase.to_dict()) for phase in DEFAULT_PHASES]
            self._recalculate_phase_timeline()
        except Exception as e:
            logger.error(f"Failed to load phases: {e}. Using defaults.")
            self.phases = [BuildPhase.from_dict(phase.to_dict()) for phase in DEFAULT_PHASES]
            self._recalculate_phase_timeline()

    def _recalculate_phase_timeline(self) -> None:
        """
        フェーズの開始・終了時刻をユーザー設定に合わせて再計算する。

        - buildSpeed（分）とdurationMultiplierを掛け合わせて各フェーズの長さを計算
        - 全体の合計が120分（7200秒）になるようスケーリング
        """
        base_minutes = max(1, self.config.buildSpeed)
        durations_minutes: List[float] = []

        for phase in self.phases:
            if phase.duration_override is not None:
                minutes = max(1.0, float(phase.duration_override))
            else:
                minutes = max(1.0, float(phase.duration_multiplier) * base_minutes)
            durations_minutes.append(minutes)

        total_minutes = sum(durations_minutes)
        if total_minutes <= 0:
            durations_minutes = [base_minutes for _ in self.phases]
            total_minutes = sum(durations_minutes)

        target_minutes = 120.0
        scale = target_minutes / total_minutes
        scaled_seconds = [max(60, int(round(m * scale * 60))) for m in durations_minutes]

        # 合計が7200秒になるよう最終フェーズで調整
        total_seconds = sum(scaled_seconds)
        adjustment = 7200 - total_seconds
        scaled_seconds[-1] = max(60, scaled_seconds[-1] + adjustment)

        start = 0
        for idx, phase in enumerate(self.phases):
            phase.start_time = start
            phase.end_time = start + scaled_seconds[idx]
            start = phase.end_time

        self.total_duration = 7200
        logger.debug("Recalculated phase timeline (buildSpeed=%s, scale=%.2f)", base_minutes, scale)

    def start(self) -> None:
        """
        スケジューラ開始

        開始時刻を記録し、Phase 1を開始
        """
        self.start_time = datetime.now()
        self.current_phase_index = 0

        logger.info(f"PhaseScheduler started at {self.start_time.strftime('%H:%M:%S')}")
        logger.info(f"Total duration: {self.total_duration//60} minutes ({len(self.phases)} phases)")

        # コンフィグに基づく静的パラメータを送信
        self._send_static_parameters()

        # Phase 1開始
        self._activate_phase(0)

    def update(self) -> None:
        """
        スケジューラ更新（定期的に呼び出し）

        現在時刻をチェックし、フェーズ切り替えが必要かを判定
        """
        if self.start_time is None:
            logger.error("Scheduler not started. Call start() first.")
            return

        # 経過時間計算（秒）
        elapsed_seconds = (datetime.now() - self.start_time).total_seconds()

        # 2時間経過でループ
        if elapsed_seconds >= self.total_duration:
            logger.info("2-hour cycle completed. Looping back to Phase 1.")
            self.start_time = datetime.now()  # 開始時刻リセット
            self.current_phase_index = 0
            self._activate_phase(0)
            return

        # 現在のフェーズを判定
        current_phase = self.phases[self.current_phase_index]

        # フェーズ終了時刻を超えたら次のフェーズへ
        if elapsed_seconds >= current_phase.end_time:
            next_index = self.current_phase_index + 1

            # 最後のフェーズを超えたらループ
            if next_index >= len(self.phases):
                logger.info("All phases completed. Looping back to Phase 1.")
                self.start_time = datetime.now()
                next_index = 0

            self._activate_phase(next_index)

    def _activate_phase(self, phase_index: int) -> None:
        """
        指定されたフェーズを有効化

        Args:
            phase_index: フェーズインデックス（0始まり）
        """
        if phase_index < 0 or phase_index >= len(self.phases):
            logger.error(f"Invalid phase index: {phase_index}")
            return

        phase = self.phases[phase_index]
        self.current_phase_index = phase_index

        logger.info("")
        logger.info("=" * 60)
        logger.info(f"🎵 Phase {phase_index + 1}: {phase.description}")
        logger.info(f"   Duration: {phase.duration_minutes:.1f} minutes")
        logger.info(f"   Density: {phase.density} ({phase.density*100:.0f}%)")
        logger.info(f"   Orchestra: {'Enabled' if phase.orchestraEnabled else 'Disabled'}")
        logger.info("=" * 60)

        # 風景的イメージ表示
        landscape = self._get_landscape_description(phase.density)
        logger.info(f"   🌄 Sonic landscape: {landscape}")
        logger.info("")

        # OSCメッセージ送信
        self._send_phase_parameters(phase)

    def _send_phase_parameters(self, phase: BuildPhase) -> None:
        """
        フェーズパラメータをOSC経由でSuperColliderに送信

        Args:
            phase: 送信するフェーズ
        """
        try:
            # Density送信
            self.osc_client.send_message("/density", phase.density)
            logger.debug(f"Sent OSC: /density {phase.density}")

            # 残響・ミックス・音量の更新
            reverb_time = phase.reverb_time if phase.reverb_time is not None else self.config.reverbTime
            self.osc_client.send_message("/reverbTime", reverb_time)
            logger.debug(f"Sent OSC: /reverbTime {reverb_time}")

            mix_value = phase.mix if phase.mix is not None else self.default_mix
            self.osc_client.send_message("/mix", mix_value)
            logger.debug(f"Sent OSC: /mix {mix_value}")

            volume_db = self.config.volume + (phase.volume_offset or 0.0)
            self.osc_client.send_message("/volume", volume_db)
            logger.debug(f"Sent OSC: /volume {volume_db}")

            # Orchestra有効化送信
            orchestra_value = 1 if phase.orchestraEnabled else 0
            self.osc_client.send_message("/orchestra", orchestra_value)
            logger.debug(f"Sent OSC: /orchestra {orchestra_value}")

            logger.info("✅ Phase parameters sent to SuperCollider")

        except Exception as e:
            logger.error(f"Failed to send OSC messages: {e}")
            logger.error("SuperCollider may not be running or OSC port is blocked")

    def _get_landscape_description(self, density: float) -> str:
        """
        密度パラメータに基づいて風景的イメージを返す

        Args:
            density: ドラム密度（0.0-1.0）

        Returns:
            風景的説明文字列
        """
        if density < 0.15:
            return "深夜の森、ほとんど無音、時折遠くで何かが動く気配"
        elif density < 0.20:
            return "静かな夜の森に時折響く遠雷のような穏やかさ"
        elif density < 0.25:
            return "昼下がりの穏やかな日常、川のせせらぎ、心地よいルーティン"
        elif density < 0.30:
            return "夜明け前、鳥が鳴き始める、生命の気配が徐々に満ちてくる"
        else:
            return "朝のカフェ、やや活発な雰囲気、集中力を要する作業"

    def get_current_phase(self) -> Optional[BuildPhase]:
        """
        現在のフェーズを返す

        Returns:
            現在のBuildPhaseまたはNone
        """
        if 0 <= self.current_phase_index < len(self.phases):
            return self.phases[self.current_phase_index]
        return None

    def get_next_phase(self) -> Optional[BuildPhase]:
        """
        次のフェーズを返す

        Returns:
            次のBuildPhaseまたはNone（最後のフェーズの場合はPhase 1）
        """
        next_index = (self.current_phase_index + 1) % len(self.phases)
        if 0 <= next_index < len(self.phases):
            return self.phases[next_index]
        return None

    def get_time_until_next_phase(self) -> Optional[int]:
        """
        次のフェーズまでの残り時間（秒）を返す

        Returns:
            残り時間（秒）またはNone
        """
        if self.start_time is None:
            return None

        current_phase = self.get_current_phase()
        if current_phase is None:
            return None

        elapsed_seconds = (datetime.now() - self.start_time).total_seconds()
        remaining = current_phase.end_time - elapsed_seconds

        return max(0, int(remaining))

    def _send_static_parameters(self) -> None:
        """
        ユーザー設定に基づく静的パラメータをSuperCollider/Tidalへ送信。
        """
        try:
            # ドラム確率（0-1で送信）
            drum_prob = max(0.0, min(1.0, self.config.drumProbability / 100.0))
            self.osc_client.send_message("/drumProbability", drum_prob)
            logger.debug(f"Sent OSC: /drumProbability {drum_prob}")

            # ローパスカットオフ
            lowpass = self.config.advanced.get("lowpassCutoff") if self.config.advanced else None
            if lowpass:
                self.osc_client.send_message("/lowpassCutoff", float(lowpass))
                logger.debug(f"Sent OSC: /lowpassCutoff {lowpass}")

            # フォールバック用に基礎音量も送信
            self.osc_client.send_message("/volume", self.config.volume)

            # ポリメータ確率（Tidal側がOSCを受け取る前提、なければ無視される）
            polymeter = self.config.advanced.get("polymeterProbability") if self.config.advanced else None
            if polymeter is not None:
                clamped = max(0.0, min(1.0, polymeter / 100.0))
                self.osc_client.send_message("/polymeter", clamped)
                logger.debug(f"Sent OSC: /polymeter {clamped}")

        except Exception as exc:
            logger.warning(f"Failed to send static OSC parameters: {exc}")


# ==================== Export Functions ====================
# エクスポート関数

def create_default_phases_file(output_path: Optional[Path] = None) -> bool:
    """
    デフォルトのphases.jsonを作成

    Args:
        output_path: 出力先パス（省略時はデフォルトパス）

    Returns:
        成功時True、失敗時False
    """
    if output_path is None:
        output_path = CONFIG_DIR / "phases.json"

    # ディレクトリ作成
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # JSON書き込み
    try:
        phases_data = [phase.to_dict() for phase in DEFAULT_PHASES]

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(phases_data, f, indent=2, ensure_ascii=False)

        logger.info(f"Default phases file created: {output_path}")
        return True

    except Exception as e:
        logger.error(f"Failed to create phases file: {e}")
        return False


"""
使用例 / Usage:

1. スケジューラ初期化:
   scheduler = PhaseScheduler()
   scheduler.load_phases()
   scheduler.start()

2. メインループで定期更新:
   while True:
       scheduler.update()
       time.sleep(60)  # 1分ごとに更新

3. 現在のフェーズ取得:
   current = scheduler.get_current_phase()
   print(f"Current phase: {current.description}")

4. 次のフェーズまでの時間:
   remaining = scheduler.get_time_until_next_phase()
   print(f"Next phase in: {remaining // 60} minutes")
"""
