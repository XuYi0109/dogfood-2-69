from dataclasses import dataclass
from typing import Dict, Any, List, Optional
import subprocess
import platform


@dataclass
class GPUInfo:
    id: int
    name: str
    memory_total_mb: float
    memory_used_mb: float
    memory_free_mb: float
    memory_usage_percent: float
    gpu_usage_percent: Optional[float]
    temperature: Optional[float]


class GPUChecker:
    def __init__(self):
        self._gpus = []
        self._init_gpus()

    def _init_gpus(self):
        try:
            import GPUtil

            gpus = GPUtil.getGPUs()
            for gpu in gpus:
                self._gpus.append(
                    GPUInfo(
                        id=gpu.id,
                        name=gpu.name,
                        memory_total_mb=gpu.memoryTotal,
                        memory_used_mb=gpu.memoryUsed,
                        memory_free_mb=gpu.memoryFree,
                        memory_usage_percent=gpu.memoryUtil * 100,
                        gpu_usage_percent=gpu.load * 100,
                        temperature=gpu.temperature,
                    )
                )
        except ImportError:
            pass
        except Exception:
            pass

    def get_gpus(self) -> List[GPUInfo]:
        return self._gpus

    def get_gpu_count(self) -> int:
        return len(self._gpus)

    def _get_windows_gpu_info(self) -> List[Dict[str, Any]]:
        gpus = []
        try:
            result = subprocess.run(
                ["wmic", "path", "win32_VideoController", "get", "name"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            lines = result.stdout.strip().split("\n")
            for line in lines[1:]:
                name = line.strip()
                if name:
                    gpus.append({"name": name, "source": "wmic"})
        except Exception:
            pass
        return gpus

    def _get_linux_gpu_info(self) -> List[Dict[str, Any]]:
        gpus = []
        try:
            result = subprocess.run(
                ["lspci"], capture_output=True, text=True, timeout=5
            )
            lines = result.stdout.split("\n")
            for line in lines:
                if "VGA" in line or "3D" in line:
                    gpus.append({"name": line.split(":")[-1].strip(), "source": "lspci"})
        except Exception:
            pass
        return gpus

    def get_basic_gpu_info(self) -> List[Dict[str, Any]]:
        if self._gpus:
            return [
                {"name": gpu.name, "source": "GPUtil", "memory_mb": gpu.memory_total_mb}
                for gpu in self._gpus
            ]

        system = platform.system()
        if system == "Windows":
            return self._get_windows_gpu_info()
        elif system == "Linux":
            return self._get_linux_gpu_info()
        return []

    def to_dict(self) -> Dict[str, Any]:
        gpus = self.get_gpus()
        basic_info = self.get_basic_gpu_info()

        return {
            "count": len(gpus) if gpus else len(basic_info),
            "gpus": [
                {
                    "id": gpu.id,
                    "name": gpu.name,
                    "memory": {
                        "total_mb": gpu.memory_total_mb,
                        "used_mb": gpu.memory_used_mb,
                        "free_mb": gpu.memory_free_mb,
                        "usage_percent": round(gpu.memory_usage_percent, 2),
                    },
                    "gpu_usage_percent": round(gpu.gpu_usage_percent, 2)
                    if gpu.gpu_usage_percent
                    else None,
                    "temperature_celsius": gpu.temperature,
                }
                for gpu in gpus
            ],
            "basic_info": basic_info if not gpus else None,
        }
