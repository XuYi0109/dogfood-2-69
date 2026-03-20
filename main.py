import typer
from typer import Option
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from pathlib import Path
from typing import Optional
from enum import Enum

from hardware_checker.checker import CPUChecker, MemoryChecker, DiskChecker, GPUChecker, NetworkChecker
from hardware_checker.report import ReportGenerator

app = typer.Typer(
    name="hardware-checker",
    help="电脑硬件性能检测工具 - 检测CPU、内存、磁盘、GPU和网络信息",
    add_completion=False,
)
console = Console()


class ReportFormat(str, Enum):
    json = "json"
    txt = "txt"


class CheckType(str, Enum):
    all = "all"
    cpu = "cpu"
    memory = "memory"
    disk = "disk"
    gpu = "gpu"
    network = "network"


def create_spinner_progress():
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
        transient=True,
    )


@app.command()
def check(
    check_type: CheckType = Option(
        CheckType.all, "--type", "-t", help="检测类型: all, cpu, memory, disk, gpu, network"
    ),
    output: Optional[Path] = Option(
        None, "--output", "-o", help="输出报告文件路径"
    ),
    format: ReportFormat = Option(
        ReportFormat.json, "--format", "-f", help="报告格式: json, txt"
    ),
):
    with create_spinner_progress() as progress:
        progress.add_task("正在收集硬件信息...", total=None)

        generator = ReportGenerator()

        if check_type == CheckType.all:
            report = generator.generate_full_report()
        elif check_type == CheckType.cpu:
            report = generator.generate_cpu_report()
        elif check_type == CheckType.memory:
            report = generator.generate_memory_report()
        elif check_type == CheckType.disk:
            report = generator.generate_disk_report()
        elif check_type == CheckType.gpu:
            report = generator.generate_gpu_report()
        elif check_type == CheckType.network:
            report = generator.generate_network_report()
        else:
            report = generator.generate_full_report()

    console.print()
    _display_report(report, check_type)

    if output:
        saved_path = generator.save_report(report, str(output), format.value)
        console.print(f"\n[green]✓[/green] 报告已保存到: {saved_path}")


@app.command()
def cpu():
    with create_spinner_progress() as progress:
        progress.add_task("正在检测CPU信息...", total=None)
        checker = CPUChecker()
        data = checker.to_dict()

    console.print()
    _display_cpu_info(data)


@app.command()
def memory():
    with create_spinner_progress() as progress:
        progress.add_task("正在检测内存信息...", total=None)
        checker = MemoryChecker()
        data = checker.to_dict()

    console.print()
    _display_memory_info(data)


@app.command()
def disk():
    with create_spinner_progress() as progress:
        progress.add_task("正在检测磁盘信息...", total=None)
        checker = DiskChecker()
        data = checker.to_dict()

    console.print()
    _display_disk_info(data)


@app.command()
def gpu():
    with create_spinner_progress() as progress:
        progress.add_task("正在检测GPU信息...", total=None)
        checker = GPUChecker()
        data = checker.to_dict()

    console.print()
    _display_gpu_info(data)


@app.command()
def network():
    with create_spinner_progress() as progress:
        progress.add_task("正在检测网络信息...", total=None)
        checker = NetworkChecker()
        data = checker.to_dict()

    console.print()
    _display_network_info(data)


@app.command()
def report(
    output: Path = Option(..., "--output", "-o", help="输出报告文件路径"),
    format: ReportFormat = Option(
        ReportFormat.json, "--format", "-f", help="报告格式: json, txt"
    ),
    check_type: CheckType = Option(
        CheckType.all, "--type", "-t", help="检测类型"
    ),
):
    with create_spinner_progress() as progress:
        progress.add_task("正在生成报告...", total=None)
        generator = ReportGenerator()

        if check_type == CheckType.all:
            report_data = generator.generate_full_report()
        elif check_type == CheckType.cpu:
            report_data = generator.generate_cpu_report()
        elif check_type == CheckType.memory:
            report_data = generator.generate_memory_report()
        elif check_type == CheckType.disk:
            report_data = generator.generate_disk_report()
        elif check_type == CheckType.gpu:
            report_data = generator.generate_gpu_report()
        elif check_type == CheckType.network:
            report_data = generator.generate_network_report()
        else:
            report_data = generator.generate_full_report()

        saved_path = generator.save_report(report_data, str(output), format.value)

    console.print(f"[green]✓[/green] 报告已生成: {saved_path}")


def _display_report(report: dict, check_type: CheckType):
    console.print(Panel.fit("[bold blue]硬件性能检测报告[/bold blue]"))
    console.print(f"[dim]检测时间: {report.get('report_time', 'N/A')}[/dim]\n")

    if check_type in [CheckType.all, CheckType.cpu] and "cpu" in report:
        _display_cpu_info(report["cpu"])

    if check_type in [CheckType.all, CheckType.memory] and "memory" in report:
        _display_memory_info(report["memory"])

    if check_type in [CheckType.all, CheckType.disk] and "disk" in report:
        _display_disk_info(report["disk"])

    if check_type in [CheckType.all, CheckType.gpu] and "gpu" in report:
        _display_gpu_info(report["gpu"])

    if check_type in [CheckType.all, CheckType.network] and "network" in report:
        _display_network_info(report["network"])


def _display_cpu_info(data: dict):
    console.print(Panel("[bold cyan]CPU 信息[/bold cyan]"))

    table = Table(show_header=False, box=None)
    table.add_column("属性", style="yellow")
    table.add_column("值", style="white")

    table.add_row("品牌", data.get("brand", "N/A"))
    table.add_row("架构", data.get("architecture", "N/A"))
    table.add_row("位数", f"{data.get('bits', 64)} bit")

    cores = data.get("cores", {})
    table.add_row("核心数", f"物理 {cores.get('physical', 'N/A')} / 逻辑 {cores.get('logical', 'N/A')}")

    freq = data.get("frequency", {})
    table.add_row("频率", f"当前 {freq.get('current_mhz', 0):.0f} MHz / 最大 {freq.get('max_mhz', 0):.0f} MHz")

    usage = data.get("usage_percent", 0)
    usage_color = "green" if usage < 50 else "yellow" if usage < 80 else "red"
    table.add_row("使用率", f"[{usage_color}]{usage:.1f}%[/{usage_color}]")

    if data.get("temperature_celsius"):
        temp = data["temperature_celsius"]
        temp_color = "green" if temp < 60 else "yellow" if temp < 80 else "red"
        table.add_row("温度", f"[{temp_color}]{temp}°C[/{temp_color}]")

    cache = data.get("cache_kb", {})
    if cache:
        cache_str = " / ".join([f"{k}: {v} KB" for k, v in cache.items()])
        table.add_row("缓存", cache_str)

    console.print(table)
    console.print()

    per_core = data.get("per_core_usage", [])
    if per_core:
        core_table = Table(title="各核心使用率", show_header=True, box=None)
        core_table.add_column("核心", style="cyan")
        core_table.add_column("使用率", style="white")

        for i, usage in enumerate(per_core):
            color = "green" if usage < 50 else "yellow" if usage < 80 else "red"
            core_table.add_row(f"Core {i}", f"[{color}]{usage:.1f}%[/{color}]")

        console.print(core_table)
        console.print()


def _display_memory_info(data: dict):
    console.print(Panel("[bold cyan]内存信息[/bold cyan]"))

    ram = data.get("ram", {})

    table = Table(title="RAM", show_header=False, box=None)
    table.add_column("属性", style="yellow")
    table.add_column("值", style="white")

    table.add_row("总容量", f"{ram.get('total_gb', 0):.2f} GB")
    table.add_row("已使用", f"{ram.get('used_gb', 0):.2f} GB")
    table.add_row("可用", f"{ram.get('available_gb', 0):.2f} GB")

    usage = ram.get("usage_percent", 0)
    usage_color = "green" if usage < 50 else "yellow" if usage < 80 else "red"
    table.add_row("使用率", f"[{usage_color}]{usage:.1f}%[/{usage_color}]")

    console.print(table)
    console.print()

    swap = data.get("swap", {})
    swap_table = Table(title="交换分区 (Swap)", show_header=False, box=None)
    swap_table.add_column("属性", style="yellow")
    swap_table.add_column("值", style="white")

    swap_table.add_row("总容量", f"{swap.get('total_gb', 0):.2f} GB")
    swap_table.add_row("已使用", f"{swap.get('used_gb', 0):.2f} GB")
    swap_table.add_row("使用率", f"{swap.get('usage_percent', 0):.1f}%")

    console.print(swap_table)
    console.print()


def _display_disk_info(data: dict):
    console.print(Panel("[bold cyan]磁盘信息[/bold cyan]"))

    partitions = data.get("partitions", [])
    for partition in partitions:
        table = Table(show_header=False, box=None)
        table.add_column("属性", style="yellow")
        table.add_column("值", style="white")

        table.add_row("挂载点", partition.get("mountpoint", "N/A"))
        table.add_row("设备", partition.get("device", "N/A"))
        table.add_row("文件系统", partition.get("fstype", "N/A"))
        table.add_row("总容量", f"{partition.get('total_gb', 0):.2f} GB")
        table.add_row("已使用", f"{partition.get('used_gb', 0):.2f} GB")
        table.add_row("可用", f"{partition.get('free_gb', 0):.2f} GB")

        usage = partition.get("usage_percent", 0)
        usage_color = "green" if usage < 50 else "yellow" if usage < 80 else "red"
        table.add_row("使用率", f"[{usage_color}]{usage:.1f}%[/{usage_color}]")

        console.print(table)
        console.print()

    io = data.get("io", {})
    io_table = Table(title="磁盘 I/O 统计", show_header=False, box=None)
    io_table.add_column("属性", style="yellow")
    io_table.add_column("值", style="white")

    io_table.add_row("读取总量", f"{io.get('read_bytes_gb', 0):.2f} GB")
    io_table.add_row("写入总量", f"{io.get('write_bytes_gb', 0):.2f} GB")
    io_table.add_row("读取次数", f"{io.get('read_count', 0):,}")
    io_table.add_row("写入次数", f"{io.get('write_count', 0):,}")

    console.print(io_table)
    console.print()


def _display_gpu_info(data: dict):
    console.print(Panel("[bold cyan]GPU 信息[/bold cyan]"))

    gpus = data.get("gpus", [])
    if gpus:
        for gpu in gpus:
            table = Table(show_header=False, box=None)
            table.add_column("属性", style="yellow")
            table.add_column("值", style="white")

            table.add_row("名称", gpu.get("name", "N/A"))

            mem = gpu.get("memory", {})
            table.add_row("显存总量", f"{mem.get('total_mb', 0):.0f} MB")
            table.add_row("显存已用", f"{mem.get('used_mb', 0):.0f} MB")
            table.add_row("显存可用", f"{mem.get('free_mb', 0):.0f} MB")

            mem_usage = mem.get("usage_percent", 0)
            mem_color = "green" if mem_usage < 50 else "yellow" if mem_usage < 80 else "red"
            table.add_row("显存使用率", f"[{mem_color}]{mem_usage:.1f}%[/{mem_color}]")

            if gpu.get("gpu_usage_percent") is not None:
                gpu_usage = gpu["gpu_usage_percent"]
                gpu_color = "green" if gpu_usage < 50 else "yellow" if gpu_usage < 80 else "red"
                table.add_row("GPU 使用率", f"[{gpu_color}]{gpu_usage:.1f}%[/{gpu_color}]")

            if gpu.get("temperature_celsius"):
                temp = gpu["temperature_celsius"]
                temp_color = "green" if temp < 60 else "yellow" if temp < 80 else "red"
                table.add_row("温度", f"[{temp_color}]{temp}°C[/{temp_color}]")

            console.print(table)
            console.print()
    else:
        basic_info = data.get("basic_info", [])
        if basic_info:
            console.print("[yellow]检测到以下显卡 (详细信息需要GPUtil支持):[/yellow]\n")
            for info in basic_info:
                console.print(f"  • {info.get('name', 'Unknown')}")
        else:
            console.print("[yellow]未检测到GPU信息[/yellow]")
        console.print()


def _display_network_info(data: dict):
    console.print(Panel("[bold cyan]网络信息[/bold cyan]"))

    table = Table(show_header=False, box=None)
    table.add_column("属性", style="yellow")
    table.add_column("值", style="white")

    table.add_row("主机名", data.get("hostname", "N/A"))
    table.add_row("活动接口数", str(data.get("active_interfaces_count", 0)))

    total_io = data.get("total_io", {})
    table.add_row("总发送", f"{total_io.get('bytes_sent_gb', 0):.4f} GB")
    table.add_row("总接收", f"{total_io.get('bytes_recv_gb', 0):.4f} GB")

    console.print(table)
    console.print()

    interfaces = data.get("interfaces", [])
    for iface in interfaces:
        if not iface.get("is_up"):
            continue

        iface_table = Table(show_header=False, box=None)
        iface_table.add_column("属性", style="yellow")
        iface_table.add_column("值", style="white")

        iface_table.add_row("接口名称", iface.get("name", "N/A"))
        iface_table.add_row("状态", "[green]UP[/green]" if iface.get("is_up") else "[red]DOWN[/red]")
        iface_table.add_row("速度", f"{iface.get('speed_mbps', 0)} Mbps")
        iface_table.add_row("MTU", str(iface.get("mtu", 0)))

        addresses = iface.get("addresses", [])
        for addr in addresses:
            family = addr.get("family", "")
            address = addr.get("address", "")
            iface_table.add_row(family, address)

        console.print(iface_table)
        console.print()


if __name__ == "__main__":
    app()
