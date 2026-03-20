import psutil
import cpuinfo
from dataclasses import dataclass
from typing import Dict, Any, Optional
import platform


@dataclass
class CPUInfo:
    brand: str
    architecture: str
    bits: int
    cores_physical: int
    cores_logical: int
    frequency_current: float
    frequency_max: float
    usage_percent: float
    temperature: Optional[float]
    cache_info: Dict[str, int]


class CPUChecker:
    def __init__(self):
        self._info = cpuinfo.get_cpu_info()

    def get_info(self) -> CPUInfo:
        return CPUInfo(
            brand=self._get_brand(),
            architecture=self._get_architecture(),
            bits=self._get_bits(),
            cores_physical=self._get_physical_cores(),
            cores_logical=self._get_logical_cores(),
            frequency_current=self._get_current_frequency(),
            frequency_max=self._get_max_frequency(),
            usage_percent=self._get_usage(),
            temperature=self._get_temperature(),
            cache_info=self._get_cache_info(),
        )

    def _get_brand(self) -> str:
        return self._info.get("brand_raw", "Unknown")

    def _get_architecture(self) -> str:
        return platform.machine()

    def _get_bits(self) -> int:
        return self._info.get("bits", 64)

    def _get_physical_cores(self) -> int:
        return psutil.cpu_count(logical=False) or 1

    def _get_logical_cores(self) -> int:
        return psutil.cpu_count(logical=True) or 1

    def _get_current_frequency(self) -> float:
        freq = psutil.cpu_freq()
        return freq.current if freq else 0.0

    def _get_max_frequency(self) -> float:
        freq = psutil.cpu_freq()
        return freq.max if freq else 0.0

    def _get_usage(self) -> float:
        return psutil.cpu_percent(interval=1)

    def _get_temperature(self) -> Optional[float]:
        try:
            temps = psutil.sensors_temperatures()
            for name, entries in temps.items():
                for entry in entries:
                    if "cpu" in name.lower() or "core" in name.lower():
                        return entry.current
            if temps:
                first_sensor = list(temps.values())[0]
                if first_sensor:
                    return first_sensor[0].current
        except (AttributeError, KeyError):
            pass
        return None

    def _get_cache_info(self) -> Dict[str, int]:
        cache = {}
        l2_cache = self._info.get("l2_cache_size")
        l3_cache = self._info.get("l3_cache_size")
        if l2_cache:
            cache["L2"] = self._parse_cache_size(l2_cache)
        if l3_cache:
            cache["L3"] = self._parse_cache_size(l3_cache)
        return cache

    def _parse_cache_size(self, size_str: str) -> int:
        size_str = str(size_str).upper()
        if "KB" in size_str:
            return int(size_str.replace("KB", "").strip())
        elif "MB" in size_str:
            return int(float(size_str.replace("MB", "").strip()) * 1024)
        try:
            return int(size_str)
        except ValueError:
            return 0

    def get_per_core_usage(self) -> list:
        return psutil.cpu_percent(interval=1, percpu=True)

    def get_load_average(self) -> tuple:
        if hasattr(psutil, "getloadavg"):
            return psutil.getloadavg()
        return (0.0, 0.0, 0.0)

    def to_dict(self) -> Dict[str, Any]:
        info = self.get_info()
        return {
            "brand": info.brand,
            "architecture": info.architecture,
            "bits": info.bits,
            "cores": {
                "physical": info.cores_physical,
                "logical": info.cores_logical,
            },
            "frequency": {
                "current_mhz": info.frequency_current,
                "max_mhz": info.frequency_max,
            },
            "usage_percent": info.usage_percent,
            "temperature_celsius": info.temperature,
            "cache_kb": info.cache_info,
            "per_core_usage": self.get_per_core_usage(),
            "load_average": self.get_load_average(),
        }
