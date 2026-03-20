import typer
from typing import Optional, List
from pathlib import Path
from enum import Enum

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .collectors import collect_all_info
from .reporters import (
    ConsoleReporter, JSONReporter, CSVReporter, TextReporter, save_report
)


app = typer.Typer(
    name="hw-detector",
    help="硬件性能检测工具 - 检测和报告系统硬件信息",
    no_args_is_help=True,
)
console = Console()


class OutputFormat(str, Enum):
    """输出格式选项"""
    CONSOLE = "console"
    JSON = "json"
    CSV = "csv"
    TEXT = "txt"


class Component(str, Enum):
    """硬件组件选项"""
    ALL = "all"
    CPU = "cpu"
    MEMORY = "memory"
    DISK = "disk"
    GPU = "gpu"
    NETWORK = "network"
    MOTHERBOARD = "motherboard"
    SYSTEM = "system"


def version_callback(value: bool):
    """版本信息回调"""
    if value:
        console.print("[bold cyan]hw-detector[/bold cyan] 版本 1.0.0")
        console.print("硬件性能检测工具")
        raise typer.Exit()


@app.callback()
def main(
    version: bool = typer.Option(
        False, "--version", "-v",
        help="显示版本信息",
        callback=version_callback,
        is_eager=True,
    ),
):
    """硬件性能检测工具"""
    pass


@app.command(name="detect")
def detect(
    component: Component = typer.Option(
        Component.ALL,
        "--component", "-c",
        help="要检测的硬件组件"
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output", "-o",
        help="输出文件路径",
        dir_okay=False,
    ),
    format: OutputFormat = typer.Option(
        OutputFormat.CONSOLE,
        "--format", "-f",
        help="输出格式"
    ),
):
    """检测硬件信息并生成报告"""
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        task = progress.add_task("正在收集硬件信息...", total=None)
        
        try:
            report = collect_all_info()
            progress.update(task, description="信息收集完成!")
        except Exception as e:
            console.print(f"[red]错误: 收集硬件信息失败 - {e}[/red]")
            raise typer.Exit(1)
    
    # 根据组件过滤输出
    if component != Component.ALL:
        # 这里可以添加组件过滤逻辑
        pass
    
    # 输出报告
    if output:
        # 保存到文件
        try:
            saved_path = save_report(report, str(output), format.value)
            console.print(f"[green]报告已保存到: {saved_path}[/green]")
        except Exception as e:
            console.print(f"[red]错误: 保存报告失败 - {e}[/red]")
            raise typer.Exit(1)
    else:
        # 输出到控制台
        if format == OutputFormat.CONSOLE:
            reporter = ConsoleReporter(report)
            reporter.generate()
        elif format == OutputFormat.JSON:
            reporter = JSONReporter(report)
            console.print(reporter.generate())
        elif format == OutputFormat.CSV:
            reporter = CSVReporter(report)
            console.print(reporter.generate())
        elif format == OutputFormat.TEXT:
            reporter = TextReporter(report)
            console.print(reporter.generate())


@app.command(name="quick")
def quick(
    output: Optional[Path] = typer.Option(
        None,
        "--output", "-o",
        help="输出文件路径",
        dir_okay=False,
    ),
):
    """快速检测 - 仅显示关键信息"""
    
    with console.status("[cyan]正在收集硬件信息...[/cyan]"):
        try:
            report = collect_all_info()
        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")
            raise typer.Exit(1)
    
    # 显示关键信息
    console.print("\n[bold cyan]═══ 硬件概览 ═══[/bold cyan]\n")
    
    # CPU
    cpu = report.cpu
    console.print(f"[green]CPU:[/green] {cpu.name}")
    console.print(f"      核心: {cpu.cores_physical} 核 / {cpu.cores_logical} 线程")
    console.print(f"      使用率: {cpu.usage_percent:.1f}%")
    if cpu.temperature:
        console.print(f"      温度: {cpu.temperature:.1f}°C")
    
    # 内存
    mem = report.memory
    console.print(f"\n[green]内存:[/green] {mem.total} (已用 {mem.percent}%)")
    
    # 磁盘
    console.print(f"\n[green]磁盘:[/green]")
    for part in report.disk.partitions[:3]:  # 最多显示3个分区
        console.print(f"      {part.device}: {part.used} / {part.total} ({part.percent}%)")
    
    # GPU
    if report.gpu:
        console.print(f"\n[green]GPU:[/green]")
        for gpu in report.gpu:
            console.print(f"      {gpu.name}: {gpu.load:.1f}% 负载, {gpu.temperature:.1f}°C")
    
    # 保存报告
    if output:
        try:
            saved_path = save_report(report, str(output), "txt")
            console.print(f"\n[green]完整报告已保存到: {saved_path}[/green]")
        except Exception as e:
            console.print(f"[red]错误: 保存报告失败 - {e}[/red]")


@app.command(name="monitor")
def monitor(
    interval: int = typer.Option(
        2,
        "--interval", "-i",
        help="刷新间隔(秒)",
        min=1,
        max=60,
    ),
    duration: Optional[int] = typer.Option(
        None,
        "--duration", "-d",
        help="监控持续时间(秒)",
        min=1,
    ),
    component: Component = typer.Option(
        Component.ALL,
        "--component", "-c",
        help="要监控的组件"
    ),
):
    """实时监控硬件状态"""
    import time
    
    console.print(f"[bold cyan]开始监控 (刷新间隔: {interval}秒)[/bold cyan]")
    console.print("[dim]按 Ctrl+C 停止[/dim]\n")
    
    start_time = time.time()
    
    try:
        while True:
            report = collect_all_info()
            
            # 清屏
            console.clear()
            
            console.print(f"[bold cyan]═══ 硬件实时监控 ═══[/bold cyan] [dim]{report.timestamp.strftime('%H:%M:%S')}[/dim]\n")
            
            if component in [Component.ALL, Component.CPU]:
                cpu = report.cpu
                console.print(f"[green]CPU:[/green] {cpu.usage_percent:.1f}%", end="")
                if cpu.temperature:
                    console.print(f" | 温度: {cpu.temperature:.1f}°C", end="")
                console.print(f" | 频率: {cpu.current_frequency:.0f} MHz")
            
            if component in [Component.ALL, Component.MEMORY]:
                mem = report.memory
                console.print(f"[green]内存:[/green] {mem.percent:.1f}% 已用 ({mem.used} / {mem.total})")
            
            if component in [Component.ALL, Component.DISK]:
                for part in report.disk.partitions[:2]:
                    console.print(f"[green]磁盘 {part.device}:[/green] {part.percent}% 已用")
            
            if component in [Component.ALL, Component.GPU] and report.gpu:
                for gpu in report.gpu:
                    console.print(f"[green]GPU {gpu.id}:[/green] {gpu.load:.1f}% 负载 | {gpu.temperature:.1f}°C")
            
            # 检查持续时间
            if duration and (time.time() - start_time) >= duration:
                console.print("\n[dim]监控结束[/dim]")
                break
            
            time.sleep(interval)
            
    except KeyboardInterrupt:
        console.print("\n[dim]监控已停止[/dim]")


@app.command(name="export")
def export(
    output: Path = typer.Argument(
        ...,
        help="输出文件路径",
        dir_okay=False,
    ),
    format: OutputFormat = typer.Option(
        OutputFormat.JSON,
        "--format", "-f",
        help="输出格式"
    ),
):
    """导出硬件报告到文件"""
    
    with console.status("[cyan]正在收集硬件信息...[/cyan]"):
        try:
            report = collect_all_info()
        except Exception as e:
            console.print(f"[red]错误: {e}[/red]")
            raise typer.Exit(1)
    
    try:
        saved_path = save_report(report, str(output), format.value)
        console.print(f"[green]报告已保存到: {saved_path}[/green]")
    except Exception as e:
        console.print(f"[red]错误: 保存报告失败 - {e}[/red]")
        raise typer.Exit(1)


@app.command(name="compare")
def compare(
    baseline: Path = typer.Argument(
        ...,
        help="基准报告文件(JSON格式)",
        exists=True,
        dir_okay=False,
    ),
):
    """对比当前硬件状态与基准报告"""
    import json
    
    # 加载基准报告
    try:
        with open(baseline, "r", encoding="utf-8") as f:
            baseline_data = json.load(f)
    except Exception as e:
        console.print(f"[red]错误: 无法加载基准报告 - {e}[/red]")
        raise typer.Exit(1)
    
    # 收集当前信息
    with console.status("[cyan]正在收集当前硬件信息...[/cyan]"):
        current_report = collect_all_info()
    
    console.print("\n[bold cyan]═══ 硬件状态对比 ═══[/bold cyan]\n")
    
    # CPU对比
    current_cpu = current_report.cpu
    baseline_cpu = baseline_data.get("cpu", {})
    
    console.print("[green]CPU:[/green]")
    if baseline_cpu.get("name") != current_cpu.name:
        console.print(f"  型号: {baseline_cpu.get('name', 'N/A')} -> {current_cpu.name}")
    
    baseline_usage = baseline_cpu.get("usage_percent", 0)
    console.print(f"  使用率: {baseline_usage:.1f}% -> {current_cpu.usage_percent:.1f}%", end="")
    diff = current_cpu.usage_percent - baseline_usage
    if diff > 0:
        console.print(f" ([red]+{diff:.1f}%[/red])")
    elif diff < 0:
        console.print(f" ([green]{diff:.1f}%[/green])")
    else:
        console.print(" ([dim]无变化[/dim])")
    
    # 内存对比
    current_mem = current_report.memory
    baseline_mem = baseline_data.get("memory", {})
    
    console.print("\n[green]内存:[/green]")
    baseline_mem_percent = baseline_mem.get("percent", 0)
    console.print(f"  使用率: {baseline_mem_percent:.1f}% -> {current_mem.percent:.1f}%", end="")
    diff = current_mem.percent - baseline_mem_percent
    if diff > 0:
        console.print(f" ([red]+{diff:.1f}%[/red])")
    elif diff < 0:
        console.print(f" ([green]{diff:.1f}%[/green])")
    else:
        console.print(" ([dim]无变化[/dim])")


if __name__ == "__main__":
    app()
