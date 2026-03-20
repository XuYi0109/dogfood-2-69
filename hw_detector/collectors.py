import psutil
import cpuinfo
import platform
import socket
import os
from datetime import datetime
from typing import List, Optional, Dict, Any
import GPUtil

from .models import (
    CPUInfo, MemoryInfo, SwapInfo, DiskInfo, DiskPartition,
    GPUInfo, NetworkInfo, NetworkInterface, MotherboardInfo,
    SystemInfo, HardwareReport
)


def bytes_to_human(bytes_value: int) -> str:
    """将字节转换为人类可读的格式"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB', 'PB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.2f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.2f} EB"


def get_cpu_info() -> CPUInfo:
    """获取CPU信息"""
    info = cpuinfo.get_cpu_info()
    
    # 获取实时频率和使用率
    current_freq = psutil.cpu_freq()
    cpu_usage = psutil.cpu_percent(interval=1)
    
    # 尝试获取温度
    temperature = None
    try:
        temps = psutil.sensors_temperatures()
        if temps:
            for name, entries in temps.items():
                if entries:
                    temperature = entries[0].current
                    break
    except:
        pass
    
    return CPUInfo(
        name=info.get('brand_raw', 'Unknown'),
        brand=info.get('vendor_id_raw', 'Unknown'),
        architecture=info.get('arch', platform.machine()),
        cores_physical=psutil.cpu_count(logical=False) or 0,
        cores_logical=psutil.cpu_count(logical=True) or 0,
        base_frequency=info.get('hz_advertised_friendly', 'Unknown'),
        max_frequency=current_freq.max if current_freq else 0.0,
        current_frequency=current_freq.current if current_freq else 0.0,
        usage_percent=cpu_usage,
        temperature=temperature,
        flags=info.get('flags', []),
        l1_cache=f"{info.get('l1_data_cache_size', 'Unknown')}" if info.get('l1_data_cache_size') else None,
        l2_cache=f"{info.get('l2_cache_size', 'Unknown')}" if info.get('l2_cache_size') else None,
        l3_cache=f"{info.get('l3_cache_size', 'Unknown')}" if info.get('l3_cache_size') else None,
        socket=info.get('socket', None)
    )


def get_memory_info() -> MemoryInfo:
    """获取内存信息"""
    mem = psutil.virtual_memory()
    return MemoryInfo(
        total=bytes_to_human(mem.total),
        available=bytes_to_human(mem.available),
        used=bytes_to_human(mem.used),
        free=bytes_to_human(mem.free),
        percent=mem.percent,
        total_bytes=mem.total,
        available_bytes=mem.available,
        used_bytes=mem.used,
        free_bytes=mem.free
    )


def get_swap_info() -> SwapInfo:
    """获取交换分区信息"""
    swap = psutil.swap_memory()
    return SwapInfo(
        total=bytes_to_human(swap.total),
        used=bytes_to_human(swap.used),
        free=bytes_to_human(swap.free),
        percent=swap.percent,
        total_bytes=swap.total,
        used_bytes=swap.used,
        free_bytes=swap.free
    )


def get_disk_info() -> DiskInfo:
    """获取磁盘信息"""
    partitions = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            partitions.append(DiskPartition(
                device=part.device,
                mountpoint=part.mountpoint,
                fstype=part.fstype,
                total=bytes_to_human(usage.total),
                used=bytes_to_human(usage.used),
                free=bytes_to_human(usage.free),
                percent=usage.percent,
                total_bytes=usage.total,
                used_bytes=usage.used,
                free_bytes=usage.free
            ))
        except (PermissionError, OSError):
            continue
    
    # 获取磁盘IO统计
    io_counters = psutil.disk_io_counters()
    return DiskInfo(
        partitions=partitions,
        io_read_bytes=io_counters.read_bytes if io_counters else 0,
        io_write_bytes=io_counters.write_bytes if io_counters else 0,
        io_read_count=io_counters.read_count if io_counters else 0,
        io_write_count=io_counters.write_count if io_counters else 0
    )


def get_gpu_info() -> List[GPUInfo]:
    """获取GPU信息"""
    gpus = []
    try:
        gpus_list = GPUtil.getGPUs()
        for gpu in gpus_list:
            gpus.append(GPUInfo(
                id=gpu.id,
                name=gpu.name,
                load=gpu.load * 100 if gpu.load else 0.0,
                memory_total=bytes_to_human(gpu.memoryTotal * 1024 * 1024),
                memory_used=bytes_to_human(gpu.memoryUsed * 1024 * 1024),
                memory_free=bytes_to_human(gpu.memoryFree * 1024 * 1024),
                memory_percent=(gpu.memoryUsed / gpu.memoryTotal * 100) if gpu.memoryTotal else 0.0,
                temperature=gpu.temperature if gpu.temperature else 0.0,
                driver=gpu.driver
            ))
    except Exception:
        pass
    return gpus


def get_network_info() -> NetworkInfo:
    """获取网络信息"""
    interfaces = []
    net_io = psutil.net_io_counters(pernic=True)
    net_if_addrs = psutil.net_if_addrs()
    net_if_stats = psutil.net_if_stats()
    
    for name, addrs in net_if_addrs.items():
        ip_address = None
        mac_address = None
        
        for addr in addrs:
            if addr.family == socket.AF_INET:
                ip_address = addr.address
            elif addr.family == psutil.AF_LINK:
                mac_address = addr.address
        
        stats = net_io.get(name, None)
        if_stats = net_if_stats.get(name, None)
        
        interfaces.append(NetworkInterface(
            name=name,
            ip_address=ip_address,
            mac_address=mac_address,
            is_up=if_stats.isup if if_stats else False,
            speed=f"{if_stats.speed} Mbps" if if_stats and if_stats.speed else None,
            bytes_sent=stats.bytes_sent if stats else 0,
            bytes_recv=stats.bytes_recv if stats else 0,
            packets_sent=stats.packets_sent if stats else 0,
            packets_recv=stats.packets_recv if stats else 0
        ))
    
    return NetworkInfo(
        interfaces=interfaces,
        hostname=socket.gethostname(),
        fqdn=socket.getfqdn()
    )


def get_motherboard_info() -> MotherboardInfo:
    """获取主板信息"""
    info = MotherboardInfo()
    
    if platform.system() == "Windows":
        try:
            import wmi
            c = wmi.WMI()
            
            # 获取主板信息
            for board in c.Win32_BaseBoard():
                info.manufacturer = board.Manufacturer
                info.product = board.Product
                info.version = board.Version
                info.serial = board.SerialNumber
            
            # 获取BIOS信息
            for bios in c.Win32_BIOS():
                info.bios_vendor = bios.Manufacturer
                info.bios_version = bios.Version
                info.bios_date = bios.ReleaseDate
        except:
            pass
    elif platform.system() == "Linux":
        try:
            # 尝试从 /sys 读取信息
            if os.path.exists("/sys/class/dmi/id/board_vendor"):
                with open("/sys/class/dmi/id/board_vendor", "r") as f:
                    info.manufacturer = f.read().strip()
            if os.path.exists("/sys/class/dmi/id/board_name"):
                with open("/sys/class/dmi/id/board_name", "r") as f:
                    info.product = f.read().strip()
            if os.path.exists("/sys/class/dmi/id/board_version"):
                with open("/sys/class/dmi/id/board_version", "r") as f:
                    info.version = f.read().strip()
            if os.path.exists("/sys/class/dmi/id/bios_vendor"):
                with open("/sys/class/dmi/id/bios_vendor", "r") as f:
                    info.bios_vendor = f.read().strip()
            if os.path.exists("/sys/class/dmi/id/bios_version"):
                with open("/sys/class/dmi/id/bios_version", "r") as f:
                    info.bios_version = f.read().strip()
            if os.path.exists("/sys/class/dmi/id/bios_date"):
                with open("/sys/class/dmi/id/bios_date", "r") as f:
                    info.bios_date = f.read().strip()
        except:
            pass
    
    return info


def get_system_info() -> SystemInfo:
    """获取系统信息"""
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    
    return SystemInfo(
        os=platform.system(),
        os_version=platform.version(),
        platform=platform.platform(),
        hostname=socket.gethostname(),
        username=os.getlogin() if hasattr(os, 'getlogin') else 'Unknown',
        boot_time=boot_time,
        python_version=platform.python_version()
    )


def collect_all_info() -> HardwareReport:
    """收集所有硬件信息"""
    return HardwareReport(
        timestamp=datetime.now(),
        system=get_system_info(),
        cpu=get_cpu_info(),
        memory=get_memory_info(),
        swap=get_swap_info(),
        disk=get_disk_info(),
        gpu=get_gpu_info(),
        network=get_network_info(),
        motherboard=get_motherboard_info()
    )
