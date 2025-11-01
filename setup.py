"""
Man of Steel風シネマティック・アンビエント音源システム
Python CLIラッパーのセットアップファイル
"""

from setuptools import setup, find_packages

setup(
    name="man-of-steel-soundtrack",
    version="1.0.0",
    description="Hans Zimmer's Man of Steel inspired cinematic ambient soundtrack generator",
    author="Your Name",
    python_requires=">=3.10",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "click>=8.1.0",          # CLIフレームワーク
        "python-osc>=1.8.0",     # OSC通信（SuperCollider/TidalCycles制御）
        "schedule>=1.2.0",       # ビルドフェーズスケジューリング
        "jsonschema>=4.20.0",    # JSON設定ファイルバリデーション
        "psutil>=5.9.0",         # CPU/メモリ監視
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
        ]
    },
    entry_points={
        "console_scripts": [
            "soundtrack=cli.soundtrack:cli",  # メインCLIコマンド
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Sound/Audio",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
)
