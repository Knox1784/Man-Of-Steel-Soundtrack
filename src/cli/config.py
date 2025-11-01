"""
Configuration Management - 設定管理
JSON設定ファイルの読み込み、バリデーション、デフォルト値管理

このモジュールは、ユーザーの設定ファイル（~/.config/man-of-steel-soundtrack/config.json）を
読み込み、JSON Schemaで検証し、無効な値があればデフォルト値にフォールバックします。

音響パラメータの意味：
- drumProbability: ドラム発生確率（%）
  → 20% = 5秒に1回程度ドラムが鳴る（静かな夜の森に時折響く遠雷のような穏やかさ）
- reverbTime: 残響減衰時間T60（秒）
  → 8秒 = 大聖堂の中で音が響くような壮大な空間感
- volume: 全体音量（dB）
  → -14dB = 作業用BGMとして快適なレベル
- buildSpeed: ビルドフェーズ継続時間（分）
  → 30分 = 緩やかな音楽的変化、長期的な呼吸
"""

import json
import os
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, field
from jsonschema import validate, ValidationError, Draft202012Validator
import logging


# 設定ディレクトリパス / Configuration directory path
CONFIG_DIR = Path.home() / ".config" / "man-of-steel-soundtrack"
CONFIG_FILE = CONFIG_DIR / "config.json"
SCHEMA_FILE = Path(__file__).parent.parent / "lib" / "schemas" / "config-schema.json"


@dataclass
class UserConfig:
    """
    ユーザー設定クラス / User Configuration Class

    全ての音響パラメータを保持し、デフォルト値を提供します。
    Holds all audio parameters and provides default values.

    Attributes:
        drumProbability (int): ドラム発生確率 0-100%
            デフォルト 20% = 5秒に1回程度のドラム（静かな森の遠雷）
            推奨範囲: 10-30% （10% = より静か、30% = より規則的）

        reverbTime (float): 残響減衰時間 T60（秒）
            デフォルト 8秒 = 大聖堂のような壮大な空間感
            推奨範囲: 6-10秒 （6秒 = よりタイト、10秒 = より深い残響）

        volume (float): 全体音量（dB）
            デフォルト -14dB = 作業用BGMとして快適なレベル
            推奨範囲: -18〜-10dB （-18dB = より控えめ、-10dB = より明瞭）

        buildSpeed (int): ビルドフェーズ継続時間（分）
            デフォルト 30分 = 緩やかな音楽的変化
            推奨範囲: 20-40分 （20分 = より頻繁な変化、40分 = より緩やか）

        orchestraEnabled (bool): オーケストラレイヤー有効化（P3機能）
            デフォルト False = 基本ドラム＋残響のみ
            True = 弦・金管のサステインレイヤー追加

        orchestraMidiPort (Optional[str]): MIDI出力ポート名
            例: "IAC Driver Bus 1"（macOS仮想MIDIポート）
            orchestraEnabled=Trueの場合のみ使用

        orchestraVolume (float): オーケストラ音量（dB）
            デフォルト -18dB = 背景和声として十分に控えめ
            基本音源より少なくとも-4dB低く設定すること

        advanced (Dict[str, Any]): 上級者向け設定
            - polymeterProbability: ポリメーター発生確率（%）
            - lowpassCutoff: ローパスフィルターカットオフ周波数（Hz）
            - bufferSize: オーディオバッファサイズ（samples）
            - sampleRate: サンプリングレート（Hz）
    """

    drumProbability: int = 20        # ドラム確率（%）
    reverbTime: float = 8.0          # 残響時間（秒）
    volume: float = -14.0            # 音量（dB）
    buildSpeed: int = 30             # ビルド速度（分）
    orchestraEnabled: bool = False   # オーケストラ有効化
    orchestraMidiPort: Optional[str] = None      # MIDIポート名
    orchestraVolume: float = -18.0   # オーケストラ音量（dB）
    advanced: Dict[str, Any] = field(default_factory=lambda: {
        "polymeterProbability": 15,  # ポリメーター確率（%）
        "lowpassCutoff": 200,        # ローパスカットオフ（Hz）
        "bufferSize": 512,           # バッファサイズ（samples）
        "sampleRate": 48000,         # サンプリングレート（Hz）
    })

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'UserConfig':
        """
        辞書からUserConfigインスタンスを作成
        Create UserConfig instance from dictionary

        Args:
            data: JSON設定データ

        Returns:
            UserConfig: 設定インスタンス
        """
        return cls(
            drumProbability=data.get("drumProbability", 20),
            reverbTime=data.get("reverbTime", 8.0),
            volume=data.get("volume", -14.0),
            buildSpeed=data.get("buildSpeed", 30),
            orchestraEnabled=data.get("orchestraEnabled", False),
            orchestraMidiPort=data.get("orchestraMidiPort"),
            orchestraVolume=data.get("orchestraVolume", -18.0),
            advanced=data.get("advanced", {
                "polymeterProbability": 15,
                "lowpassCutoff": 200,
                "bufferSize": 512,
                "sampleRate": 48000,
            }),
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        UserConfigを辞書に変換
        Convert UserConfig to dictionary

        Returns:
            Dict: JSON互換の辞書
        """
        return {
            "drumProbability": self.drumProbability,
            "reverbTime": self.reverbTime,
            "volume": self.volume,
            "buildSpeed": self.buildSpeed,
            "orchestraEnabled": self.orchestraEnabled,
            "orchestraMidiPort": self.orchestraMidiPort,
            "orchestraVolume": self.orchestraVolume,
            "advanced": self.advanced,
        }


def load_schema() -> Dict[str, Any]:
    """
    JSON Schemaをロード
    Load JSON Schema for validation

    Returns:
        Dict: JSON Schemaオブジェクト

    Raises:
        FileNotFoundError: スキーマファイルが見つからない場合
        json.JSONDecodeError: スキーマが無効なJSONの場合
    """
    if not SCHEMA_FILE.exists():
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_FILE}")

    with open(SCHEMA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def validate_config(config_data: Dict[str, Any]) -> Tuple[bool, List[str], List[str]]:
    """
    設定データをJSON Schemaで検証し、警告も生成
    Validate configuration against JSON Schema and generate warnings

    検証内容：
    1. 必須フィールドの存在確認
    2. 値の型チェック（int, float, bool, str）
    3. 範囲チェック（minimum/maximum）
    4. 推奨範囲との比較（警告生成）

    Args:
        config_data: 検証する設定データ

    Returns:
        Tuple[bool, List[str], List[str]]: (有効性, エラーリスト, 警告リスト)
            - bool: True=有効, False=無効
            - List[str]: エラーメッセージのリスト
            - List[str]: 警告メッセージのリスト

    Examples:
        >>> is_valid, errors, warnings = validate_config({"drumProbability": 20, ...})
        >>> if not is_valid:
        ...     print("Errors:", errors)
        >>> if warnings:
        ...     print("Warnings:", warnings)
    """
    schema = load_schema()
    validator = Draft202012Validator(schema)
    errors = []
    warnings = []

    # JSON Schema検証 / JSON Schema validation
    for error in validator.iter_errors(config_data):
        errors.append(f"{'.'.join(map(str, error.path))}: {error.message}")

    # 推奨範囲チェック（警告生成） / Recommended range checks (warnings)
    if "drumProbability" in config_data:
        prob = config_data["drumProbability"]
        if prob < 10:
            warnings.append(
                f"drumProbability ({prob}%) is lower than recommended (10-30%). "
                f"音が非常に疎らになります（静寂が支配的）"
            )
        elif prob > 30:
            warnings.append(
                f"drumProbability ({prob}%) is higher than recommended (10-30%). "
                f"集中を妨げる可能性があります（規則的な鼓動が目立つ）"
            )

    if "reverbTime" in config_data:
        reverb = config_data["reverbTime"]
        if reverb < 6:
            warnings.append(
                f"reverbTime ({reverb} sec) is lower than recommended (6-10 sec). "
                f"空間感が減少します（よりタイトな音響）"
            )
        elif reverb > 10:
            warnings.append(
                f"reverbTime ({reverb} sec) is higher than recommended (6-10 sec). "
                f"低域が濁る可能性があります（過度に深い残響）"
            )

    if "volume" in config_data:
        vol = config_data["volume"]
        if vol > -10:
            warnings.append(
                f"volume ({vol} dB) is higher than recommended (-18 to -10 dB). "
                f"聴覚疲労の原因となる可能性があります"
            )
        elif vol < -18:
            warnings.append(
                f"volume ({vol} dB) is lower than recommended (-18 to -10 dB). "
                f"音が小さすぎて効果が薄れる可能性があります"
            )

    if "buildSpeed" in config_data:
        speed = config_data["buildSpeed"]
        if isinstance(speed, (int, float)):
            if speed < 20:
                warnings.append(
                    f"buildSpeed ({speed} min) is lower than recommended (20-40 min). "
                    f"フェーズ切り替えが頻繁すぎて落ち着かない可能性があります"
                )
            elif speed > 40:
                warnings.append(
                    f"buildSpeed ({speed} min) is higher than recommended (20-40 min). "
                    f"音楽的変化が遅すぎて単調に感じる可能性があります"
                )

    # Advanced settings warnings
    if "advanced" in config_data and isinstance(config_data["advanced"], dict):
        advanced = config_data["advanced"]

        if "polymeterProbability" in advanced:
            poly_prob = advanced["polymeterProbability"]
            if isinstance(poly_prob, (int, float)) and poly_prob > 30:
                warnings.append(
                    f"advanced.polymeterProbability ({poly_prob}%) is higher than recommended (0-30%). "
                    f"リズムが複雑すぎて気が散る可能性があります"
                )

        if "bufferSize" in advanced:
            buffer = advanced["bufferSize"]
            if isinstance(buffer, (int, float)):
                if buffer < 256:
                    warnings.append(
                        f"advanced.bufferSize ({buffer} samples) is lower than recommended (512-2048). "
                        f"オーディオドロップアウトのリスクが高まります"
                    )
                elif buffer > 2048:
                    warnings.append(
                        f"advanced.bufferSize ({buffer} samples) is higher than recommended (512-2048). "
                        f"レイテンシが大きすぎる可能性があります（～{buffer/48000*1000:.1f}ms）"
                    )

        if "lowpassCutoff" in advanced:
            cutoff = advanced["lowpassCutoff"]
            if isinstance(cutoff, (int, float)):
                if cutoff < 150:
                    warnings.append(
                        f"advanced.lowpassCutoff ({cutoff} Hz) is lower than recommended (150-300 Hz). "
                        f"音が籠もりすぎる可能性があります"
                    )
                elif cutoff > 300:
                    warnings.append(
                        f"advanced.lowpassCutoff ({cutoff} Hz) is higher than recommended (150-300 Hz). "
                        f"低域の特徴が失われる可能性があります"
                    )

    return (len(errors) == 0, errors, warnings)


def load_config(config_path: Optional[Path] = None) -> UserConfig:
    """
    設定ファイルをロードし、バリデーション後にUserConfigを返す
    Load configuration file, validate, and return UserConfig

    処理フロー：
    1. 設定ファイルの存在確認
    2. JSONパース
    3. JSON Schemaバリデーション
    4. エラーがあればデフォルト値にフォールバック
    5. UserConfigインスタンス生成

    Args:
        config_path: 設定ファイルパス（省略時はデフォルトパス使用）

    Returns:
        UserConfig: ロードされた設定（エラー時はデフォルト値）

    Examples:
        >>> config = load_config()  # デフォルトパスから読み込み
        >>> config = load_config(Path("~/my-config.json").expanduser())  # カスタムパス
    """
    logger = logging.getLogger(__name__)

    # 設定ファイルパス決定 / Determine config file path
    if config_path is None:
        config_path = CONFIG_FILE
    else:
        config_path = Path(config_path).expanduser()

    # 設定ファイルが存在しない場合はデフォルト値を返す
    if not config_path.exists():
        logger.warning(f"Config file not found: {config_path}. Using defaults.")
        return UserConfig()

    # JSON読み込み / Load JSON
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in config file: {e}. Using defaults.")
        return UserConfig()
    except Exception as e:
        logger.error(f"Failed to read config file: {e}. Using defaults.")
        return UserConfig()

    # バリデーション / Validation
    is_valid, errors, warnings = validate_config(config_data)

    if not is_valid:
        logger.error(f"Config validation failed: {errors}. Using defaults.")
        return UserConfig()

    if warnings:
        for warning in warnings:
            logger.warning(f"Config warning: {warning}")

    # UserConfig生成 / Create UserConfig
    return UserConfig.from_dict(config_data)


def save_config(config: UserConfig, config_path: Optional[Path] = None, with_comments: bool = False) -> bool:
    """
    UserConfigを設定ファイルに保存
    Save UserConfig to configuration file

    Args:
        config: 保存するUserConfigインスタンス
        config_path: 保存先パス（省略時はデフォルトパス使用）
        with_comments: Trueの場合、風景コメント付きで保存

    Returns:
        bool: 保存成功時True、失敗時False

    Examples:
        >>> config = UserConfig(drumProbability=15, reverbTime=10)
        >>> save_config(config)
        True
        >>> save_config(config, with_comments=True)  # コメント付き
        True
    """
    logger = logging.getLogger(__name__)

    # 保存先パス決定 / Determine save path
    if config_path is None:
        config_path = CONFIG_FILE
    else:
        config_path = Path(config_path).expanduser()

    # ディレクトリ作成 / Create directory
    config_path.parent.mkdir(parents=True, exist_ok=True)

    # JSON保存 / Save JSON
    try:
        if with_comments:
            # コメント付きでJSON風の文字列を生成
            config_content = _generate_config_with_comments(config)
            with open(config_path, 'w', encoding='utf-8') as f:
                f.write(config_content)
        else:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config.to_dict(), f, indent=2, ensure_ascii=False)

        logger.info(f"Config saved to: {config_path}")
        return True
    except Exception as e:
        logger.error(f"Failed to save config: {e}")
        return False


def _generate_config_with_comments(config: UserConfig) -> str:
    """
    風景的イメージコメント付きの設定ファイル文字列を生成
    Generate configuration file string with landscape imagery comments

    Args:
        config: UserConfigインスタンス

    Returns:
        str: コメント付き設定ファイルの内容
    """
    lines = [
        "{",
        '  "_comment": "Man of Steel風シネマティック・アンビエント音源システム設定ファイル",',
        '  "_version": "1.0.0",',
        '  "_documentation": "https://github.com/your-username/man-of-steel-soundtrack/blob/main/specs/001-cinematic-ambient-soundtrack/quickstart.md",',
        "",
        "  // ==================== 基本設定 / Basic Settings ====================",
        "",
        "  // ドラム発生確率（%）- 0から100の整数",
        "  // 推奨範囲: 10-30%",
        "  // 風景的イメージ:",
        "  //   10% = 静かな夜の森に時折響く遠雷のような穏やかさ",
        "  //   20% = 昼下がりの穏やかな日常、川のせせらぎ、心地よいルーティン",
        "  //   30% = 朝のカフェ、やや活発な雰囲気、集中力を要する作業",
        f'  "drumProbability": {config.drumProbability},',
        "",
        "  // 残響減衰時間 T60（秒）- 1.0から15.0の浮動小数点数",
        "  // 推奨範囲: 6-10秒",
        "  // 風景的イメージ:",
        "  //   6秒  = よりタイトで明瞭な空間感、小さめのコンサートホール",
        "  //   8秒  = 大聖堂の中で音が響くような壮大な空間感",
        "  //   10秒 = より巨大な教会のような深い残響、時間の流れを忘れる",
        f'  "reverbTime": {config.reverbTime},',
        "",
        "  // 全体音量（dB）- -60.0から0.0の浮動小数点数",
        "  // 推奨範囲: -18 to -10 dB",
        "  // 風景的イメージ:",
        "  //   -18dB = より控えめ、睡眠前のリラックスに適した音量",
        "  //   -14dB = 作業用BGMとして快適なレベル、集中を妨げない",
        "  //   -10dB = より明瞭、アクティブな作業に適した音量",
        f'  "volume": {config.volume},',
        "",
        "  // ビルドフェーズ継続時間（分）- 10から60の整数",
        "  // 推奨範囲: 20-40分",
        "  // 風景的イメージ:",
        "  //   20分 = より頻繁な音楽的変化、ポモドーロテクニックに適合",
        "  //   30分 = 緩やかな音楽的変化、長期的な呼吸",
        "  //   40分 = より緩やか、深い集中状態の維持",
        f'  "buildSpeed": {config.buildSpeed},',
        "",
        "  // ==================== オーケストラ設定 / Orchestra Settings (P3 機能) ====================",
        "",
        "  // オーケストラレイヤー有効化 - trueまたはfalse",
        "  // false = 基本ドラム＋残響のみ（P1機能）",
        "  // true  = 弦・金管のサステインレイヤー追加（P3機能、外部音源が必要）",
        f'  "orchestraEnabled": {"true" if config.orchestraEnabled else "false"},',
        "",
        "  // MIDI出力ポート名 - 文字列またはnull",
        "  // 例: \"IAC Driver Bus 1\"（macOS仮想MIDIポート）",
        "  // orchestraEnabled=trueの場合のみ使用",
        f'  "orchestraMidiPort": {json.dumps(config.orchestraMidiPort)},',
        "",
        "  // オーケストラ音量（dB）- -60.0から0.0の浮動小数点数",
        "  // 推奨: 基本音源より少なくとも-4dB低く設定",
        "  // -18dB = 背景和声として十分に控えめ",
        f'  "orchestraVolume": {config.orchestraVolume},',
        "",
        "  // ==================== 上級者向け設定 / Advanced Settings ====================",
        "",
        '  "advanced": {',
        "    // ポリメーター発生確率（%）- 0から100の整数",
        "    // 推奨範囲: 0-30%",
        "    // 0% = 単純なリズム、30% = 複雑なリズム（3:2, 5:4ポリリズム）",
        f'    "polymeterProbability": {config.advanced["polymeterProbability"]},',
        "",
        "    // ローパスフィルターカットオフ周波数（Hz）- 50から500の整数",
        "    // 推奨範囲: 150-300 Hz",
        "    // 低い値 = 音が籠もる、高い値 = 低域の特徴が失われる",
        f'    "lowpassCutoff": {config.advanced["lowpassCutoff"]},',
        "",
        "    // オーディオバッファサイズ（samples）- 64から4096の整数",
        "    // 推奨範囲: 512-2048",
        "    // 小さい値 = 低レイテンシだがCPU負荷増、大きい値 = 高レイテンシだがCPU負荷減",
        f'    "bufferSize": {config.advanced["bufferSize"]},',
        "",
        "    // サンプリングレート（Hz）- 44100または48000",
        "    // 48000 = ブロードキャスト標準、44100 = CD標準",
        f'    "sampleRate": {config.advanced["sampleRate"]}',
        "  }",
        "}"
    ]

    return "\n".join(lines)
