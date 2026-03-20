import json
import csv
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree
from rich import box

from .models import HardwareReport


class ReportGenerator:
    """报告生成器基类"""
    
    def __init__(self, report: HardwareReport):
        self.report = report
    
    def generate(self) -> str:
        raise NotImplementedError


class ConsoleReporter(ReportGenerator):
    """控制台报告生成器"""
    
    def __init__(self, report: HardwareReport):
        super().__init__(report)
        self.console = Console()
    
    def generate(self):
        """生成控制台报告"""
        # 标题
        self.console.print(Panel.fit(
            f"[bold cyan]硬件性能检测报告[/bold cyan]\n"
            f"[dim]生成时间: {self.report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}[/dim]",
            border_style="cyan"
        ))
        
        # 系统信息
        self._print_system_info()
        
        # CPU信息
        self._print_cpu_info()
        
        # 内存信息
        self._print_memory_info()
        
        # 磁盘信息
        self._print_disk_info()
        
        # GPU信息
        self._print_gpu_info()
        
        # 网络信息
        self._print_network_info()
        
        # 主板信息
        self._print_motherboard_info()
    
    def _print_system_info(self):
        sys = self.report.system
        table = Table(title="[bold green]系统信息[/bold green]", box=box.ROUNDED)
        table.add_column("项目", style="cyan")
        table.add_column("值", style="white")
        
        table.add_row("操作系统", f"{sys.os} {sys.os_version}")
        table.add_row("平台", sys.platform)
        table.add_row("主机名", sys.hostname)
        table.add_row("用户名", sys.username)
        table.add_row("启动时间", sys.boot_time.strftime('%Y-%m-%d %H:%M:%S'))
        table.add_row("Python版本", sys.python_version)
        
        self.console.print(table)
        self.console.print()
    
    def _print_cpu_info(self):
        cpu = self.report.cpu
        table = Table(title="[bold green]CPU信息[/bold green]", box=box.ROUNDED)
        table.add_column("项目", style="cyan")
        table.add_column("值", style="white")
        
        table.add_row("型号", cpu.name)
        table.add_row("品牌", cpu.brand)
        table.add_row("架构", cpu.architecture)
        table.add_row("物理核心", str(cpu.cores_physical))
        table.add_row("逻辑核心", str(cpu.cores_logical))
        table.add_row("基准频率", str(cpu.base_frequency))
        table.add_row("最大频率", f"{cpu.max_frequency:.2f} MHz")
        table.add_row("当前频率", f"{cpu.current_frequency:.2f} MHz")
        table.add_row("使用率", f"{cpu.usage_percent:.1f}%")
        if cpu.temperature:
            table.add_row("温度", f"{cpu.temperature:.1f}°C")
        if cpu.l1_cache:
            table.add_row("L1缓存", cpu.l1_cache)
        if cpu.l2_cache:
            table.add_row("L2缓存", cpu.l2_cache)
        if cpu.l3_cache:
            table.add_row("L3缓存", cpu.l3_cache)
        
        self.console.print(table)
        self.console.print()
    
    def _print_memory_info(self):
        mem = self.report.memory
        swap = self.report.swap
        
        table = Table(title="[bold green]内存信息[/bold green]", box=box.ROUNDED)
        table.add_column("项目", style="cyan")
        table.add_column("物理内存", style="white")
        table.add_column("交换分区", style="yellow")
        
        table.add_row("总容量", mem.total, swap.total)
        table.add_row("已使用", mem.used, swap.used)
        table.add_row("可用", mem.available, swap.free)
        table.add_row("使用率", f"{mem.percent}%", f"{swap.percent}%")
        
        self.console.print(table)
        self.console.print()
    
    def _print_disk_info(self):
        disk = self.report.disk
        
        table = Table(title="[bold green]磁盘信息[/bold green]", box=box.ROUNDED)
        table.add_column("设备", style="cyan")
        table.add_column("挂载点", style="white")
        table.add_column("文件系统", style="dim")
        table.add_column("总容量", style="green")
        table.add_column("已使用", style="yellow")
        table.add_column("可用", style="blue")
        table.add_column("使用率", style="red")
        
        for part in disk.partitions:
            table.add_row(
                part.device,
                part.mountpoint,
                part.fstype,
                part.total,
                part.used,
                part.free,
                f"{part.percent}%"
            )
        
        self.console.print(table)
        
        # IO统计
        io_table = Table(title="[bold green]磁盘IO统计[/bold green]", box=box.ROUNDED)
        io_table.add_column("项目", style="cyan")
        io_table.add_column("数值", style="white")
        
        from .collectors import bytes_to_human
        io_table.add_row("读取字节", bytes_to_human(disk.io_read_bytes))
        io_table.add_row("写入字节", bytes_to_human(disk.io_write_bytes))
        io_table.add_row("读取次数", str(disk.io_read_count))
        io_table.add_row("写入次数", str(disk.io_write_count))
        
        self.console.print(io_table)
        self.console.print()
    
    def _print_gpu_info(self):
        if not self.report.gpu:
            self.console.print("[dim]未检测到GPU信息[/dim]")
            return
        
        for gpu in self.report.gpu:
            table = Table(title=f"[bold green]GPU {gpu.id}: {gpu.name}[/bold green]", box=box.ROUNDED)
            table.add_column("项目", style="cyan")
            table.add_column("值", style="white")
            
            table.add_row("负载", f"{gpu.load:.1f}%")
            table.add_row("显存总量", gpu.memory_total)
            table.add_row("显存已用", gpu.memory_used)
            table.add_row("显存可用", gpu.memory_free)
            table.add_row("显存使用率", f"{gpu.memory_percent:.1f}%")
            table.add_row("温度", f"{gpu.temperature:.1f}°C")
            if gpu.driver:
                table.add_row("驱动版本", gpu.driver)
            
            self.console.print(table)
        
        self.console.print()
    
    def _print_network_info(self):
        net = self.report.network
        
        table = Table(title="[bold green]网络信息[/bold green]", box=box.ROUNDED)
        table.add_column("接口", style="cyan")
        table.add_column("IP地址", style="white")
        table.add_column("MAC地址", style="dim")
        table.add_column("状态", style="green")
        table.add_column("速度", style="yellow")
        
        from .collectors import bytes_to_human
        for iface in net.interfaces:
            status = "[green]Up[/green]" if iface.is_up else "[red]Down[/red]"
            table.add_row(
                iface.name,
                iface.ip_address or "N/A",
                iface.mac_address or "N/A",
                status,
                iface.speed or "N/A"
            )
        
        self.console.print(table)
        
        # 流量统计
        traffic_table = Table(title="[bold green]网络流量统计[/bold green]", box=box.ROUNDED)
        traffic_table.add_column("接口", style="cyan")
        traffic_table.add_column("发送", style="green")
        traffic_table.add_column("接收", style="blue")
        
        for iface in net.interfaces:
            if iface.bytes_sent > 0 or iface.bytes_recv > 0:
                traffic_table.add_row(
                    iface.name,
                    bytes_to_human(iface.bytes_sent),
                    bytes_to_human(iface.bytes_recv)
                )
        
        self.console.print(traffic_table)
        self.console.print()
    
    def _print_motherboard_info(self):
        mb = self.report.motherboard
        
        table = Table(title="[bold green]主板/BIOS信息[/bold green]", box=box.ROUNDED)
        table.add_column("项目", style="cyan")
        table.add_column("值", style="white")
        
        if mb.manufacturer:
            table.add_row("制造商", mb.manufacturer)
        if mb.product:
            table.add_row("产品", mb.product)
        if mb.version:
            table.add_row("版本", mb.version)
        if mb.bios_vendor:
            table.add_row("BIOS厂商", mb.bios_vendor)
        if mb.bios_version:
            table.add_row("BIOS版本", mb.bios_version)
        if mb.bios_date:
            table.add_row("BIOS日期", mb.bios_date)
        
        self.console.print(table)
        self.console.print()


class JSONReporter(ReportGenerator):
    """JSON报告生成器"""
    
    def generate(self) -> str:
        """生成JSON格式报告"""
        return json.dumps(self.report.to_dict(), indent=2, default=str)


class CSVReporter(ReportGenerator):
    """CSV报告生成器"""
    
    def generate(self) -> str:
        """生成CSV格式报告"""
        rows = []
        
        # 系统信息
        rows.append(["类别", "项目", "值"])
        rows.append(["系统", "操作系统", f"{self.report.system.os} {self.report.system.os_version}"])
        rows.append(["系统", "平台", self.report.system.platform])
        rows.append(["系统", "主机名", self.report.system.hostname])
        rows.append(["系统", "用户名", self.report.system.username])
        rows.append(["系统", "启动时间", self.report.system.boot_time.strftime('%Y-%m-%d %H:%M:%S')])
        
        # CPU信息
        cpu = self.report.cpu
        rows.append(["CPU", "型号", cpu.name])
        rows.append(["CPU", "品牌", cpu.brand])
        rows.append(["CPU", "架构", cpu.architecture])
        rows.append(["CPU", "物理核心", str(cpu.cores_physical)])
        rows.append(["CPU", "逻辑核心", str(cpu.cores_logical)])
        rows.append(["CPU", "当前频率", f"{cpu.current_frequency:.2f} MHz"])
        rows.append(["CPU", "使用率", f"{cpu.usage_percent:.1f}%"])
        
        # 内存信息
        mem = self.report.memory
        rows.append(["内存", "总容量", mem.total])
        rows.append(["内存", "已使用", mem.used])
        rows.append(["内存", "可用", mem.available])
        rows.append(["内存", "使用率", f"{mem.percent}%"])
        
        # 磁盘信息
        for part in self.report.disk.partitions:
            rows.append(["磁盘", f"{part.device} 总容量", part.total])
            rows.append(["磁盘", f"{part.device} 已使用", part.used])
            rows.append(["磁盘", f"{part.device} 使用率", f"{part.percent}%"])
        
        # GPU信息
        for gpu in self.report.gpu:
            rows.append([f"GPU {gpu.id}", "型号", gpu.name])
            rows.append([f"GPU {gpu.id}", "负载", f"{gpu.load:.1f}%"])
            rows.append([f"GPU {gpu.id}", "显存已用", gpu.memory_used])
            rows.append([f"GPU {gpu.id}", "温度", f"{gpu.temperature:.1f}°C"])
        
        # 网络信息
        for iface in self.report.network.interfaces:
            if iface.ip_address:
                rows.append(["网络", f"{iface.name} IP", iface.ip_address])
        
        # 主板信息
        mb = self.report.motherboard
        if mb.manufacturer:
            rows.append(["主板", "制造商", mb.manufacturer])
        if mb.bios_version:
            rows.append(["BIOS", "版本", mb.bios_version])
        
        # 生成CSV内容
        import io
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerows(rows)
        return output.getvalue()


class TextReporter(ReportGenerator):
    """纯文本报告生成器"""
    
    def generate(self) -> str:
        """生成纯文本格式报告"""
        lines = []
        lines.append("=" * 60)
        lines.append("硬件性能检测报告")
        lines.append(f"生成时间: {self.report.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 60)
        lines.append("")
        
        # 系统信息
        sys = self.report.system
        lines.append("【系统信息】")
        lines.append(f"  操作系统: {sys.os} {sys.os_version}")
        lines.append(f"  平台: {sys.platform}")
        lines.append(f"  主机名: {sys.hostname}")
        lines.append(f"  用户名: {sys.username}")
        lines.append(f"  启动时间: {sys.boot_time.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"  Python版本: {sys.python_version}")
        lines.append("")
        
        # CPU信息
        cpu = self.report.cpu
        lines.append("【CPU信息】")
        lines.append(f"  型号: {cpu.name}")
        lines.append(f"  品牌: {cpu.brand}")
        lines.append(f"  架构: {cpu.architecture}")
        lines.append(f"  物理核心: {cpu.cores_physical}")
        lines.append(f"  逻辑核心: {cpu.cores_logical}")
        lines.append(f"  当前频率: {cpu.current_frequency:.2f} MHz")
        lines.append(f"  使用率: {cpu.usage_percent:.1f}%")
        if cpu.temperature:
            lines.append(f"  温度: {cpu.temperature:.1f}°C")
        lines.append("")
        
        # 内存信息
        mem = self.report.memory
        lines.append("【内存信息】")
        lines.append(f"  总容量: {mem.total}")
        lines.append(f"  已使用: {mem.used} ({mem.percent}%)")
        lines.append(f"  可用: {mem.available}")
        lines.append("")
        
        # 磁盘信息
        lines.append("【磁盘信息】")
        for part in self.report.disk.partitions:
            lines.append(f"  {part.device} ({part.mountpoint}):")
            lines.append(f"    总容量: {part.total}")
            lines.append(f"    已使用: {part.used} ({part.percent}%)")
            lines.append(f"    可用: {part.free}")
        lines.append("")
        
        # GPU信息
        if self.report.gpu:
            lines.append("【GPU信息】")
            for gpu in self.report.gpu:
                lines.append(f"  GPU {gpu.id}: {gpu.name}")
                lines.append(f"    负载: {gpu.load:.1f}%")
                lines.append(f"    显存: {gpu.memory_used} / {gpu.memory_total}")
                lines.append(f"    温度: {gpu.temperature:.1f}°C")
            lines.append("")
        
        # 网络信息
        lines.append("【网络信息】")
        lines.append(f"  主机名: {self.report.network.hostname}")
        for iface in self.report.network.interfaces:
            if iface.ip_address:
                lines.append(f"  {iface.name}: {iface.ip_address}")
        lines.append("")
        
        # 主板信息
        mb = self.report.motherboard
        if mb.manufacturer:
            lines.append("【主板/BIOS信息】")
            lines.append(f"  制造商: {mb.manufacturer}")
            if mb.product:
                lines.append(f"  产品: {mb.product}")
            if mb.bios_version:
                lines.append(f"  BIOS版本: {mb.bios_version}")
            lines.append("")
        
        lines.append("=" * 60)
        lines.append("报告结束")
        lines.append("=" * 60)
        
        return "\n".join(lines)


def save_report(report: HardwareReport, output_path: str, format: str = "json"):
    """保存报告到文件"""
    path = Path(output_path)
    
    if format.lower() == "json":
        reporter = JSONReporter(report)
        if not path.suffix:
            path = path.with_suffix(".json")
    elif format.lower() == "csv":
        reporter = CSVReporter(report)
        if not path.suffix:
            path = path.with_suffix(".csv")
    elif format.lower() == "txt":
        reporter = TextReporter(report)
        if not path.suffix:
            path = path.with_suffix(".txt")
    else:
        raise ValueError(f"不支持的格式: {format}")
    
    content = reporter.generate()
    path.write_text(content, encoding="utf-8")
    return path
