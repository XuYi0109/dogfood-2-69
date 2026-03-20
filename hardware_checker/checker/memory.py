import psutil
from dataclasses import dataclass
from typing import Dict, Any
import platform


@dataclass
class MemoryInfo:
    total_gb: float
    available_gb: float
    used_gb: float
    usage_percent: float
    swap_total_gb: float
    swap_used_gb: float
    swap_free_gb: float
    swap_usage_percent: float


class MemoryChecker:
    def __init__(self):
        pass

    def get_info(self) -> MemoryInfo:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()

        return MemoryInfo(
            total_gb=self._bytes_to_gb(mem.total),
            available_gb=self._bytes_to_gb(mem.available),
            used_gb=self._bytes_to_gb(mem.used),
            usage_percent=mem.percent,
            swap_total_gb=self._bytes_to_gb(swap.total),
            swap_used_gb=self._bytes_to_gb(swap.used),
            swap_free_gb=self._bytes_to_gb(swap.free),
            swap_usage_percent=swap.percent,
        )

    def _bytes_to_gb(self, bytes_value: int) -> float:
        return round(bytes_value / (1024**3), 2)

    def _bytes_to_mb(self, bytes_value: int) -> float:
        return round(bytes_value / (1024**2), 2)

    def get_detailed_memory_info(self) -> Dict[str, Any]:
        mem = psutil.virtual_memory()
        return {
            "total": self._bytes_to_gb(mem.total),
            "available": self._bytes_to_gb(mem.available),
            "used": self._bytes_to_gb(mem.used),
            "free": self._bytes_to_gb(mem.free),
            "active": self._bytes_to_gb(mem.active) if hasattr(mem, "active") else None,
            "inactive": self._bytes_to_gb(mem.inactive) if hasattr(mem, "inactive") else None,
            "buffers": self._bytes_to_gb(mem.buffers) if hasattr(mem, "buffers") else None,
            "cached": self._bytes_to_gb(mem.cached) if hasattr(mem, "cached") else None,
            "shared": self._bytes_to_gb(mem.shared) if hasattr(mem, "shared") else None,
            "slab": self._bytes_to_gb(mem.slab) if hasattr(mem, "slab") else None,
        }

    def get_swap_info(self) -> Dict[str, Any]:
        swap = psutil.swap_memory()
        return {
            "total_gb": self._bytes_to_gb(swap.total),
            "used_gb": self._bytes_to_gb(swap.used),
            "free_gb": self._bytes_to_gb(swap.free),
            "usage_percent": swap.percent,
            "sin_gb": self._bytes_to_gb(swap.sin) if swap.sin else 0,
            "sout_gb": self._bytes_to_gb(swap.sout) if swap.sout else 0,
        }

    def to_dict(self) -> Dict[str, Any]:
        info = self.get_info()
        return {
            "ram": {
                "total_gb": info.total_gb,
                "available_gb": info.available_gb,
                "used_gb": info.used_gb,
                "usage_percent": info.usage_percent,
                "details": self.get_detailed_memory_info(),
            },
            "swap": {
                "total_gb": info.swap_total_gb,
                "used_gb": info.swap_used_gb,
                "free_gb": info.swap_free_gb,
                "usage_percent": info.swap_usage_percent,
            },
        }
