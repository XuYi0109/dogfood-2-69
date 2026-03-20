#!/usr/bin/env python3
"""
硬件性能检测工具

一个功能完整的命令行工具，用于检测和报告计算机硬件信息。
支持CPU、内存、磁盘、GPU、网络等多种硬件组件的检测。

使用方法:
    python main.py --help
    python main.py detect
    python main.py quick
    python main.py monitor
"""

from hw_detector.cli import app

if __name__ == "__main__":
    app()
