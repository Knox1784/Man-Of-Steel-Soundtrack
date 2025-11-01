"""
Performance Monitor - パフォーマンス監視
CPU/メモリ使用率の監視と警告

このモジュールは、soundtrack実行中のシステムリソース使用状況を監視し、
パフォーマンス目標（CPU<15%, Memory<500MB）を超えた場合に警告を発行します。

パフォーマンス目標：
- CPU使用率: 平均15%以下（2時間連続）
- メモリ使用量: 500MB以下
- オーディオドロップアウト: 0回（10分あたり）

風景的イメージ：
モニター = 体温計、健康状態を常に確認して異常を早期発見する番人
"""

import logging
import psutil
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta


logger = logging.getLogger(__name__)


# ==================== Performance Metrics ====================
# パフォーマンスメトリクス

@dataclass
class PerformanceMetrics:
    """
    パフォーマンスメトリクスデータクラス

    Attributes:
        timestamp: 測定時刻
        cpu_percent: CPU使用率（%）
        memory_mb: メモリ使用量（MB）
        audio_dropouts: オーディオドロップアウト回数

    測定の意味：
        cpu_percent 15% = 静かなバックグラウンド処理、他のアプリに影響なし
        memory_mb 500MB = 軽量、ブラウザ1タブ程度のメモリ消費
        audio_dropouts 0 = 完璧な音質、途切れなし
    """

    timestamp: datetime
    cpu_percent: float
    memory_mb: float
    audio_dropouts: int = 0

    def is_healthy(self) -> bool:
        """
        パフォーマンス目標を満たしているかチェック

        Returns:
            True=健全、False=目標未達成
        """
        return (
            self.cpu_percent <= 15.0 and
            self.memory_mb <= 500.0 and
            self.audio_dropouts == 0
        )

    def get_warnings(self) -> List[str]:
        """
        警告メッセージのリストを返す

        Returns:
            警告メッセージのリスト（問題なければ空リスト）
        """
        warnings = []

        if self.cpu_percent > 15.0:
            warnings.append(
                f"CPU usage ({self.cpu_percent:.1f}%) exceeds target (15%). "
                f"Consider increasing buffer size or reducing reverb time."
            )

        if self.cpu_percent > 30.0:
            warnings.append(
                f"⚠️  CPU usage critically high ({self.cpu_percent:.1f}%). "
                f"Audio dropouts may occur. Reduce buffer size immediately."
            )

        if self.memory_mb > 500.0:
            warnings.append(
                f"Memory usage ({self.memory_mb:.0f} MB) exceeds target (500 MB). "
                f"Check for memory leaks."
            )

        if self.memory_mb > 800.0:
            warnings.append(
                f"⚠️  Memory usage critically high ({self.memory_mb:.0f} MB). "
                f"Restart may be required."
            )

        if self.audio_dropouts > 0:
            warnings.append(
                f"⚠️  Audio dropouts detected ({self.audio_dropouts}). "
                f"Increase buffer size or reduce CPU load."
            )

        return warnings


# ==================== Performance Monitor ====================
# パフォーマンスモニター

class PerformanceMonitor:
    """
    パフォーマンス監視クラス

    機能:
    1. 定期的にCPU/メモリ使用率を測定
    2. パフォーマンス履歴を記録（最大100サンプル）
    3. 平均値・最大値を計算
    4. 目標未達成時に警告ログ出力
    """

    def __init__(self, max_history: int = 100):
        """
        初期化

        Args:
            max_history: 履歴保持数（デフォルト100サンプル）
        """
        self.max_history = max_history
        self.history: List[PerformanceMetrics] = []
        self.audio_dropout_count = 0

        logger.info("PerformanceMonitor initialized")

    def measure(self, pid: Optional[int] = None) -> PerformanceMetrics:
        """
        現在のパフォーマンスメトリクスを測定

        Args:
            pid: 測定対象のプロセスID（省略時は全体システム）

        Returns:
            PerformanceMetrics: 測定結果
        """
        timestamp = datetime.now()

        if pid is not None:
            # 特定プロセスの測定
            try:
                process = psutil.Process(pid)

                # CPU使用率（interval=0.1秒で測定）
                cpu_percent = process.cpu_percent(interval=0.1)

                # メモリ使用量（MB）
                memory_info = process.memory_info()
                memory_mb = memory_info.rss / (1024 * 1024)

            except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
                logger.error(f"Failed to measure process {pid}: {e}")
                # フォールバック: システム全体を測定
                cpu_percent = psutil.cpu_percent(interval=0.1)
                memory_mb = psutil.virtual_memory().used / (1024 * 1024)

        else:
            # システム全体の測定
            cpu_percent = psutil.cpu_percent(interval=0.1)
            memory_mb = psutil.virtual_memory().used / (1024 * 1024)

        # メトリクス作成
        metrics = PerformanceMetrics(
            timestamp=timestamp,
            cpu_percent=cpu_percent,
            memory_mb=memory_mb,
            audio_dropouts=self.audio_dropout_count
        )

        # 履歴に追加
        self.history.append(metrics)

        # 履歴上限管理
        if len(self.history) > self.max_history:
            self.history.pop(0)

        # 警告チェック
        warnings = metrics.get_warnings()
        for warning in warnings:
            logger.warning(warning)

        return metrics

    def get_average_metrics(self, duration_minutes: int = 10) -> Optional[PerformanceMetrics]:
        """
        指定時間内の平均メトリクスを計算

        Args:
            duration_minutes: 集計期間（分）

        Returns:
            平均メトリクス、データ不足の場合はNone
        """
        if not self.history:
            return None

        # 集計開始時刻
        cutoff_time = datetime.now() - timedelta(minutes=duration_minutes)

        # 期間内のメトリクスを抽出
        recent_metrics = [m for m in self.history if m.timestamp >= cutoff_time]

        if not recent_metrics:
            return None

        # 平均計算
        avg_cpu = sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics)
        avg_memory = sum(m.memory_mb for m in recent_metrics) / len(recent_metrics)
        total_dropouts = sum(m.audio_dropouts for m in recent_metrics)

        return PerformanceMetrics(
            timestamp=datetime.now(),
            cpu_percent=avg_cpu,
            memory_mb=avg_memory,
            audio_dropouts=total_dropouts
        )

    def get_max_metrics(self) -> Optional[PerformanceMetrics]:
        """
        履歴内の最大メトリクスを返す

        Returns:
            最大メトリクス、データなしの場合はNone
        """
        if not self.history:
            return None

        max_cpu = max(m.cpu_percent for m in self.history)
        max_memory = max(m.memory_mb for m in self.history)
        total_dropouts = sum(m.audio_dropouts for m in self.history)

        return PerformanceMetrics(
            timestamp=datetime.now(),
            cpu_percent=max_cpu,
            memory_mb=max_memory,
            audio_dropouts=total_dropouts
        )

    def report_audio_dropout(self) -> None:
        """
        オーディオドロップアウトを記録

        オーディオドロップアウト:
        音が途切れる現象、CPUやバッファサイズ不足が原因
        """
        self.audio_dropout_count += 1
        logger.warning(
            f"⚠️  Audio dropout detected (total: {self.audio_dropout_count}). "
            f"Consider increasing buffer size."
        )

    def get_summary(self) -> Dict[str, Any]:
        """
        パフォーマンスサマリーを辞書形式で返す

        Returns:
            サマリー辞書（JSON互換）
        """
        if not self.history:
            return {
                "status": "no_data",
                "message": "No performance data available"
            }

        current = self.history[-1]
        avg_10min = self.get_average_metrics(10)
        max_metrics = self.get_max_metrics()

        return {
            "status": "healthy" if current.is_healthy() else "warning",
            "current": {
                "cpu_percent": round(current.cpu_percent, 1),
                "memory_mb": round(current.memory_mb, 0),
                "audio_dropouts": current.audio_dropouts
            },
            "average_10min": {
                "cpu_percent": round(avg_10min.cpu_percent, 1) if avg_10min else None,
                "memory_mb": round(avg_10min.memory_mb, 0) if avg_10min else None
            } if avg_10min else None,
            "maximum": {
                "cpu_percent": round(max_metrics.cpu_percent, 1) if max_metrics else None,
                "memory_mb": round(max_metrics.memory_mb, 0) if max_metrics else None
            } if max_metrics else None,
            "warnings": current.get_warnings()
        }


"""
使用方法 / Usage:

1. モニター初期化:
   monitor = PerformanceMonitor()

2. 定期測定:
   metrics = monitor.measure(pid=12345)
   print(f"CPU: {metrics.cpu_percent}%")
   print(f"Memory: {metrics.memory_mb} MB")

3. 平均メトリクス取得:
   avg = monitor.get_average_metrics(10)  # 過去10分の平均
   print(f"Average CPU (10min): {avg.cpu_percent}%")

4. サマリー取得（JSON形式）:
   summary = monitor.get_summary()
   import json
   print(json.dumps(summary, indent=2))

5. オーディオドロップアウト記録:
   monitor.report_audio_dropout()
"""
