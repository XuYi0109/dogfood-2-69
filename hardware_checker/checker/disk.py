import psutil
import platform
from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass
class PartitionInfo:
    device: str
    mountpoint: str
    fstype: str
    opts: str
    total_gb: float
    used_gb: float
    free_gb: float
    usage_percent: float


@dataclass
class DiskIOInfo:
    read_count: int
    write_count: int
    read_bytes_gb: float
    write_bytes_gb: float
    read_time_ms: int
    write_time_ms: int


class DiskChecker:
    def __init__(self):
        pass

    def get_partitions(self) -> List[PartitionInfo]:
        partitions = []
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                partitions.append(
                    PartitionInfo(
                        device=partition.device,
                        mountpoint=partition.mountpoint,
                        fstype=partition.fstype,
                        opts=partition.opts,
                        total_gb=self._bytes_to_gb(usage.total),
                        used_gb=self._bytes_to_gb(usage.used),
                        free_gb=self._bytes_to_gb(usage.free),
                        usage_percent=usage.percent,
                    )
                )
            except (PermissionError, OSError):
                continue
        return partitions

    def get_io_info(self) -> DiskIOInfo:
        io = psutil.disk_io_counters()
        if io:
            return DiskIOInfo(
                read_count=io.read_count,
                write_count=io.write_count,
                read_bytes_gb=self._bytes_to_gb(io.read_bytes),
                write_bytes_gb=self._bytes_to_gb(io.write_bytes),
                read_time_ms=io.read_time,
                write_time_ms=io.write_time,
            )
        return DiskIOInfo(0, 0, 0.0, 0.0, 0, 0)

    def _bytes_to_gb(self, bytes_value: int) -> float:
        return round(bytes_value / (1024**3), 2)

    def get_system_disk(self) -> Optional[PartitionInfo]:
        system_root = "C:\\" if platform.system() == "Windows" else "/"
        for partition in self.get_partitions():
            if partition.mountpoint == system_root:
                return partition
        return None

    def to_dict(self) -> Dict[str, Any]:
        partitions = self.get_partitions()
        io_info = self.get_io_info()
        system_disk = self.get_system_disk()

        return {
            "partitions": [
                {
                    "device": p.device,
                    "mountpoint": p.mountpoint,
                    "fstype": p.fstype,
                    "opts": p.opts,
                    "total_gb": p.total_gb,
                    "used_gb": p.used_gb,
                    "free_gb": p.free_gb,
                    "usage_percent": p.usage_percent,
                }
                for p in partitions
            ],
            "io": {
                "read_count": io_info.read_count,
                "write_count": io_info.write_count,
                "read_bytes_gb": io_info.read_bytes_gb,
                "write_bytes_gb": io_info.write_bytes_gb,
                "read_time_ms": io_info.read_time_ms,
                "write_time_ms": io_info.write_time_ms,
            },
            "system_disk": {
                "device": system_disk.device,
                "mountpoint": system_disk.mountpoint,
                "total_gb": system_disk.total_gb,
                "used_gb": system_disk.used_gb,
                "free_gb": system_disk.free_gb,
                "usage_percent": system_disk.usage_percent,
            }
            if system_disk
            else None,
        }
