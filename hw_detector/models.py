from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class CPUInfo(BaseModel):
    name: str
    brand: str
    architecture: str
    cores_physical: int
    cores_logical: int
    base_frequency: str
    max_frequency: float
    current_frequency: float
    usage_percent: float
    temperature: Optional[float] = None
    flags: List[str]
    l1_cache: Optional[str] = None
    l2_cache: Optional[str] = None
    l3_cache: Optional[str] = None
    socket: Optional[str] = None


class MemoryInfo(BaseModel):
    total: str
    available: str
    used: str
    free: str
    percent: float
    total_bytes: int
    available_bytes: int
    used_bytes: int
    free_bytes: int


class SwapInfo(BaseModel):
    total: str
    used: str
    free: str
    percent: float
    total_bytes: int
    used_bytes: int
    free_bytes: int


class DiskPartition(BaseModel):
    device: str
    mountpoint: str
    fstype: str
    total: str
    used: str
    free: str
    percent: float
    total_bytes: int
    used_bytes: int
    free_bytes: int


class DiskInfo(BaseModel):
    partitions: List[DiskPartition]
    io_read_bytes: int
    io_write_bytes: int
    io_read_count: int
    io_write_count: int


class GPUInfo(BaseModel):
    id: int
    name: str
    load: float
    memory_total: str
    memory_used: str
    memory_free: str
    memory_percent: float
    temperature: float
    driver: Optional[str] = None


class NetworkInterface(BaseModel):
    name: str
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    is_up: bool
    speed: Optional[str] = None
    bytes_sent: int
    bytes_recv: int
    packets_sent: int
    packets_recv: int


class NetworkInfo(BaseModel):
    interfaces: List[NetworkInterface]
    hostname: str
    fqdn: str


class MotherboardInfo(BaseModel):
    manufacturer: Optional[str] = None
    product: Optional[str] = None
    version: Optional[str] = None
    serial: Optional[str] = None
    bios_vendor: Optional[str] = None
    bios_version: Optional[str] = None
    bios_date: Optional[str] = None


class SystemInfo(BaseModel):
    os: str
    os_version: str
    platform: str
    hostname: str
    username: str
    boot_time: datetime
    python_version: str


class HardwareReport(BaseModel):
    timestamp: datetime
    system: SystemInfo
    cpu: CPUInfo
    memory: MemoryInfo
    swap: SwapInfo
    disk: DiskInfo
    gpu: List[GPUInfo]
    network: NetworkInfo
    motherboard: MotherboardInfo
    
    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()
