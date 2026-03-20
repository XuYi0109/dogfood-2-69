import json
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path
import platform

from ..checker import CPUChecker, MemoryChecker, DiskChecker, GPUChecker, NetworkChecker


class ReportGenerator:
    def __init__(self):
        self.cpu_checker = CPUChecker()
        self.memory_checker = MemoryChecker()
        self.disk_checker = DiskChecker()
        self.gpu_checker = GPUChecker()
        self.network_checker = NetworkChecker()

    def generate_full_report(self) -> Dict[str, Any]:
        return {
            "report_time": datetime.now().isoformat(),
            "system_info": self._get_system_info(),
            "cpu": self.cpu_checker.to_dict(),
            "memory": self.memory_checker.to_dict(),
            "disk": self.disk_checker.to_dict(),
            "gpu": self.gpu_checker.to_dict(),
            "network": self.network_checker.to_dict(),
        }

    def _get_system_info(self) -> Dict[str, str]:
        return {
            "system": platform.system(),
            "node": platform.node(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
        }

    def generate_cpu_report(self) -> Dict[str, Any]:
        return {
            "report_time": datetime.now().isoformat(),
            "cpu": self.cpu_checker.to_dict(),
        }

    def generate_memory_report(self) -> Dict[str, Any]:
        return {
            "report_time": datetime.now().isoformat(),
            "memory": self.memory_checker.to_dict(),
        }

    def generate_disk_report(self) -> Dict[str, Any]:
        return {
            "report_time": datetime.now().isoformat(),
            "disk": self.disk_checker.to_dict(),
        }

    def generate_gpu_report(self) -> Dict[str, Any]:
        return {
            "report_time": datetime.now().isoformat(),
            "gpu": self.gpu_checker.to_dict(),
        }

    def generate_network_report(self) -> Dict[str, Any]:
        return {
            "report_time": datetime.now().isoformat(),
            "network": self.network_checker.to_dict(),
        }

    def save_report(
        self, report: Dict[str, Any], filepath: str, format: str = "json"
    ) -> str:
        path = Path(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)

        if format.lower() == "json":
            with open(path, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
        elif format.lower() == "txt":
            content = self._format_text_report(report)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
        else:
            raise ValueError(f"Unsupported format: {format}")

        return str(path.absolute())

    def _format_text_report(self, report: Dict[str, Any]) -> str:
        lines = []
        lines.append("=" * 60)
        lines.append("硬件性能检测报告")
        lines.append("=" * 60)
        lines.append(f"报告生成时间: {report.get('report_time', 'N/A')}")
        lines.append("")

        if "system_info" in report:
            lines.append("-" * 40)
            lines.append("系统信息")
            lines.append("-" * 40)
            sys_info = report["system_info"]
            for key, value in sys_info.items():
                lines.append(f"  {key}: {value}")
            lines.append("")

        if "cpu" in report:
            lines.append("-" * 40)
            lines.append("CPU 信息")
            lines.append("-" * 40)
            cpu = report["cpu"]
            lines.append(f"  品牌: {cpu.get('brand', 'N/A')}")
            lines.append(f"  架构: {cpu.get('architecture', 'N/A')}")
            lines.append(f"  位数: {cpu.get('bits', 'N/A')} bit")
            cores = cpu.get("cores", {})
            lines.append(
                f"  核心: 物理 {cores.get('physical', 'N/A')} / 逻辑 {cores.get('logical', 'N/A')}"
            )
            freq = cpu.get("frequency", {})
            lines.append(
                f"  频率: 当前 {freq.get('current_mhz', 0):.0f} MHz / 最大 {freq.get('max_mhz', 0):.0f} MHz"
            )
            lines.append(f"  使用率: {cpu.get('usage_percent', 0):.1f}%")
            if cpu.get("temperature_celsius"):
                lines.append(f"  温度: {cpu.get('temperature_celsius')}°C")
            lines.append("")

        if "memory" in report:
            lines.append("-" * 40)
            lines.append("内存信息")
            lines.append("-" * 40)
            mem = report["memory"]
            ram = mem.get("ram", {})
            lines.append(f"  总内存: {ram.get('total_gb', 0):.2f} GB")
            lines.append(f"  已使用: {ram.get('used_gb', 0):.2f} GB")
            lines.append(f"  可用: {ram.get('available_gb', 0):.2f} GB")
            lines.append(f"  使用率: {ram.get('usage_percent', 0):.1f}%")
            swap = mem.get("swap", {})
            lines.append(f"  交换分区总量: {swap.get('total_gb', 0):.2f} GB")
            lines.append(f"  交换分区使用率: {swap.get('usage_percent', 0):.1f}%")
            lines.append("")

        if "disk" in report:
            lines.append("-" * 40)
            lines.append("磁盘信息")
            lines.append("-" * 40)
            disk = report["disk"]
            for partition in disk.get("partitions", []):
                lines.append(f"  分区: {partition.get('mountpoint', 'N/A')}")
                lines.append(f"    设备: {partition.get('device', 'N/A')}")
                lines.append(f"    类型: {partition.get('fstype', 'N/A')}")
                lines.append(f"    总容量: {partition.get('total_gb', 0):.2f} GB")
                lines.append(f"    已使用: {partition.get('used_gb', 0):.2f} GB")
                lines.append(f"    使用率: {partition.get('usage_percent', 0):.1f}%")
                lines.append("")
            io = disk.get("io", {})
            lines.append(f"  I/O 读取: {io.get('read_bytes_gb', 0):.2f} GB")
            lines.append(f"  I/O 写入: {io.get('write_bytes_gb', 0):.2f} GB")
            lines.append("")

        if "gpu" in report:
            lines.append("-" * 40)
            lines.append("GPU 信息")
            lines.append("-" * 40)
            gpu = report["gpu"]
            lines.append(f"  GPU 数量: {gpu.get('count', 0)}")
            for g in gpu.get("gpus", []):
                lines.append(f"  GPU {g.get('id', 0)}: {g.get('name', 'N/A')}")
                mem = g.get("memory", {})
                lines.append(f"    显存: {mem.get('total_mb', 0):.0f} MB")
                lines.append(f"    显存使用率: {mem.get('usage_percent', 0):.1f}%")
                if g.get("gpu_usage_percent"):
                    lines.append(f"    GPU 使用率: {g.get('gpu_usage_percent'):.1f}%")
                if g.get("temperature_celsius"):
                    lines.append(f"    温度: {g.get('temperature_celsius')}°C")
            if not gpu.get("gpus") and gpu.get("basic_info"):
                for info in gpu.get("basic_info", []):
                    lines.append(f"  检测到: {info.get('name', 'N/A')}")
            lines.append("")

        if "network" in report:
            lines.append("-" * 40)
            lines.append("网络信息")
            lines.append("-" * 40)
            net = report["network"]
            lines.append(f"  主机名: {net.get('hostname', 'N/A')}")
            lines.append(f"  活动接口数: {net.get('active_interfaces_count', 0)}")
            total_io = net.get("total_io", {})
            lines.append(f"  总发送: {total_io.get('bytes_sent_gb', 0):.4f} GB")
            lines.append(f"  总接收: {total_io.get('bytes_recv_gb', 0):.4f} GB")
            lines.append("")

        lines.append("=" * 60)
        lines.append("报告结束")
        lines.append("=" * 60)

        return "\n".join(lines)
