#!/usr/bin/env python3
"""
硬件性能检测工具 - 使用 Python 和 Typer 框架
实现电脑硬件各种性能的检测和检测报告生成
"""
import typer
import psutil
import platform
import time
import json
import re
import cpuinfo
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn
from rich.syntax import Syntax
from typing import Optional

app = typer.Typer(
    name="hw-monitor",
    help="电脑硬件性能检测工具",
    add_completion=False,
)

console = Console()

def get_size(bytes, suffix="B"):
    """将字节转换为易读的格式"""
    factor = 1024
    for unit in ["", "K", "M", "G", "T", "P"]:
        if bytes < factor:
            return f"{bytes:.2f} {unit}{suffix}"
        bytes /= factor
    return f"{bytes:.2f} P{suffix}"

@app.command()
def all(output: Optional[str] = None):
    """显示所有硬件信息"""
    console.print(Panel.fit("[bold blue]硬件性能检测报告[/bold blue]", border_style="blue"))
    
    # 系统信息
    system_info()
    
    # CPU信息
    cpu_info()
    
    # 内存信息
    memory_info()
    
    # 磁盘信息
    disk_info()
    
    # 网络信息
    network_info()
    
    # GPU信息（如果可用）
    gpu_info()
    
    # 如果指定了输出文件，保存报告
    if output:
        save_report(output)

@app.command()
def system():
    """显示系统基本信息"""
    system_info()

def system_info():
    """获取并显示系统基本信息"""
    console.print("\n[bold green]=== 系统基本信息 ===[/bold green]")
    table = Table(show_header=False, box=None)
    table.add_column("项目", style="cyan")
    table.add_column("值", style="white")
    
    uname = platform.uname()
    table.add_row("操作系统", f"{uname.system} {uname.release}")
    table.add_row("系统版本", uname.version)
    table.add_row("计算机名", uname.node)
    table.add_row("处理器架构", uname.machine)
    table.add_row("Python版本", platform.python_version())
    table.add_row("开机时间", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(psutil.boot_time())))
    
    console.print(table)

@app.command()
def cpu():
    """显示CPU详细信息"""
    cpu_info()

def cpu_info():
    """获取并显示CPU信息"""
    console.print("\n[bold green]=== CPU 信息 ===[/bold green]")
    
    # 使用 py-cpuinfo 获取详细信息
    info = cpuinfo.get_cpu_info()
    
    table = Table(show_header=False, box=None)
    table.add_column("项目", style="cyan")
    table.add_column("值", style="white")
    
    table.add_row("CPU型号", info.get('brand_raw', '未知'))
    table.add_row("物理核心数", str(psutil.cpu_count(logical=False)))
    table.add_row("逻辑核心数", str(psutil.cpu_count(logical=True)))
    table.add_row("最大频率", f"{info.get('hz_advertised_friendly', '未知')}")
    table.add_row("当前频率", f"{info.get('hz_actual_friendly', '未知')}")
    
    # CPU使用率
    cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
    avg_percent = sum(cpu_percent) / len(cpu_percent)
    
    table.add_row("平均使用率", f"{avg_percent:.1f}%")
    
    console.print(table)
    
    # 显示每个核心的使用率
    console.print("\n[cyan]各核心使用率:[/cyan]")
    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
    ) as progress:
        for i, percent in enumerate(cpu_percent):
            task = progress.add_task(f"核心 {i}", total=100)
            progress.update(task, completed=percent)

@app.command()
def memory():
    """显示内存详细信息"""
    memory_info()

def memory_info():
    """获取并显示内存信息"""
    console.print("\n[bold green]=== 内存信息 ===[/bold green]")
    svmem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    
    table = Table(show_header=False, box=None)
    table.add_column("项目", style="cyan")
    table.add_column("值", style="white")
    
    table.add_row("总内存", get_size(svmem.total))
    table.add_row("已用内存", get_size(svmem.used))
    table.add_row("可用内存", get_size(svmem.available))
    table.add_row("内存使用率", f"{svmem.percent}%")
    table.add_row("交换分区总量", get_size(swap.total))
    table.add_row("交换分区已用", get_size(swap.used))
    table.add_row("交换分区使用率", f"{swap.percent}%")
    
    console.print(table)
    
    # 内存使用率进度条
    console.print("\n[cyan]内存使用情况:[/cyan]")
    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=60),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
    ) as progress:
        task = progress.add_task("内存使用率", total=100)
        progress.update(task, completed=svmem.percent)

@app.command()
def disk():
    """显示磁盘详细信息"""
    disk_info()

def disk_info():
    """获取并显示磁盘信息"""
    console.print("\n[bold green]=== 磁盘信息 ===[/bold green]")
    
    partitions = psutil.disk_partitions()
    
    for part in partitions:
        try:
            usage = psutil.disk_usage(part.mountpoint)
            console.print(f"\n[cyan]盘符: {part.device}[/cyan]")
            console.print(f"  挂载点: {part.mountpoint}")
            console.print(f"  文件系统: {part.fstype}")
            console.print(f"  总容量: {get_size(usage.total)}")
            console.print(f"  已用: {get_size(usage.used)} ({usage.percent}%)")
            console.print(f"  可用: {get_size(usage.free)}")
        except (PermissionError, OSError):
            continue
    
    # 磁盘IO信息
    disk_io = psutil.disk_io_counters()
    if disk_io:
        console.print("\n[cyan]磁盘IO统计:[/cyan]")
        table = Table(show_header=False, box=None)
        table.add_column("项目", style="cyan")
        table.add_column("值", style="white")
        table.add_row("读取次数", str(disk_io.read_count))
        table.add_row("写入次数", str(disk_io.write_count))
        table.add_row("读取总量", get_size(disk_io.read_bytes))
        table.add_row("写入总量", get_size(disk_io.write_bytes))
        console.print(table)

@app.command()
def network():
    """显示网络详细信息"""
    network_info()

def network_info():
    """获取并显示网络信息"""
    console.print("\n[bold green]=== 网络信息 ===[/bold green]")
    
    interfaces = psutil.net_if_addrs()
    stats = psutil.net_if_stats()
    
    for iface_name, iface_addrs in interfaces.items():
        console.print(f"\n[cyan]网卡: {iface_name}[/cyan]")
        if iface_name in stats:
            console.print(f"  状态: {'[green]已连接[/green]' if stats[iface_name].isup else '[red]已断开[/red]'}")
            console.print(f"  速度: {stats[iface_name].speed} Mbps")
        
        for addr in iface_addrs:
            if addr.family == 2:  # IPv4
                console.print(f"  IPv4: {addr.address}")
                console.print(f"  子网掩码: {addr.netmask}")
            elif addr.family == 23:  # IPv6
                console.print(f"  IPv6: {addr.address}")
    
    # 网络IO
    net_io = psutil.net_io_counters()
    console.print("\n[cyan]网络IO统计:[/cyan]")
    table = Table(show_header=False, box=None)
    table.add_column("项目", style="cyan")
    table.add_column("值", style="white")
    table.add_row("发送字节", get_size(net_io.bytes_sent))
    table.add_row("接收字节", get_size(net_io.bytes_recv))
    table.add_row("发送数据包", str(net_io.packets_sent))
    table.add_row("接收数据包", str(net_io.packets_recv))
    console.print(table)

@app.command()
def gpu():
    """显示GPU信息（如果可用）"""
    gpu_info()

def gpu_info():
    """获取并显示GPU信息"""
    console.print("\n[bold green]=== GPU 信息 ===[/bold green]")
    
    try:
        # 尝试获取GPU信息（Windows系统）
        import subprocess
        result = subprocess.run(
            ['wmic', 'path', 'win32_VideoController', 'get', 'name,AdapterRAM,DriverVersion'],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            if len(lines) > 1:
                # 获取列位置（通过标题行）
                header = lines[0]
                adapterram_col = header.find('AdapterRAM')
                driverversion_col = header.find('DriverVersion')
                name_col = header.find('Name')
                
                # 跳过标题行，处理每个GPU
                for line in lines[1:]:
                    line = line.strip()
                    if line:
                        # 按列位置分割
                        adapterram = line[:driverversion_col].strip()
                        driver_version = line[driverversion_col:name_col].strip()
                        name = line[name_col:].strip()
                        
                        console.print(f"[cyan]显卡型号:[/cyan] {name}")
                        if adapterram.isdigit():
                            console.print(f"[cyan]显存大小:[/cyan] {get_size(int(adapterram))}")
                        console.print(f"[cyan]驱动版本:[/cyan] {driver_version}")
                        console.print("---")
                return
        
        console.print("[yellow]未检测到GPU信息[/yellow]")
        
    except Exception as e:
        console.print(f"[yellow]获取GPU信息失败: {str(e)}[/yellow]")

@app.command()
def monitor(
    interval: int = typer.Option(2, help="监控间隔（秒）"),
    duration: int = typer.Option(30, help="监控时长（秒）")
):
    """实时监控系统资源"""
    console.print(Panel.fit(f"[bold blue]实时监控 - 时长: {duration}秒, 间隔: {interval}秒[/bold blue]", border_style="blue"))
    
    start_time = time.time()
    end_time = start_time + duration
    
    try:
        while time.time() < end_time:
            remaining = int(end_time - time.time())
            console.print(f"\n[bold green]剩余时间: {remaining}秒[/bold green]")
            
            # CPU使用率
            cpu_percent = psutil.cpu_percent(interval=0.5)
            # 内存使用率
            mem_percent = psutil.virtual_memory().percent
            
            # 显示
            with Progress(
                TextColumn("[progress.description]{task.description}"),
                BarColumn(bar_width=50),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            ) as progress:
                cpu_task = progress.add_task(f"CPU 使用率", total=100)
                mem_task = progress.add_task(f"内存使用率", total=100)
                progress.update(cpu_task, completed=cpu_percent)
                progress.update(mem_task, completed=mem_percent)
            
            if remaining > 0:
                time.sleep(min(interval, remaining))
    
    except KeyboardInterrupt:
        console.print("\n[yellow]监控已停止[/yellow]")
    
    console.print("\n[bold green]监控结束[/bold green]")

def save_report(filename: str):
    """保存检测报告到文件"""
    report_data = {
        "report_time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),
        "system": {
            "os": platform.system(),
            "os_version": platform.version(),
            "machine": platform.machine(),
            "python_version": platform.python_version(),
            "boot_time": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(psutil.boot_time()))
        },
        "cpu": {
            "physical_cores": psutil.cpu_count(logical=False),
            "logical_cores": psutil.cpu_count(logical=True),
            "usage_percent": psutil.cpu_percent(interval=0.5)
        },
        "memory": {
            "total": psutil.virtual_memory().total,
            "used": psutil.virtual_memory().used,
            "available": psutil.virtual_memory().available,
            "percent": psutil.virtual_memory().percent
        },
        "disk": [],
        "network": {}
    }
    
    # 磁盘信息
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            report_data["disk"].append({
                "device": part.device,
                "mountpoint": part.mountpoint,
                "fstype": part.fstype,
                "total": usage.total,
                "used": usage.used,
                "free": usage.free,
                "percent": usage.percent
            })
        except:
            pass
    
    # 网络IO
    net_io = psutil.net_io_counters()
    report_data["network"] = {
        "bytes_sent": net_io.bytes_sent,
        "bytes_recv": net_io.bytes_recv,
        "packets_sent": net_io.packets_sent,
        "packets_recv": net_io.packets_recv
    }
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(report_data, f, indent=2, ensure_ascii=False)
    
    console.print(f"\n[green]报告已保存到: {filename}[/green]")

if __name__ == "__main__":
    app()
