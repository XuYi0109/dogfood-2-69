import psutil
import socket
from dataclasses import dataclass
from typing import Dict, Any, List, Optional


@dataclass
class NetworkInterfaceInfo:
    name: str
    is_up: bool
    speed_mbps: int
    mtu: int
    addresses: List[Dict[str, str]]
    bytes_sent_gb: float
    bytes_recv_gb: float
    packets_sent: int
    packets_recv: int
    errors_in: int
    errors_out: int
    drops_in: int
    drops_out: int


class NetworkChecker:
    def __init__(self):
        pass

    def get_interfaces(self) -> List[NetworkInterfaceInfo]:
        interfaces = []
        io_counters = psutil.net_io_counters(pernic=True)

        for name, addrs in psutil.net_if_addrs().items():
            stats = psutil.net_if_stats().get(name)
            io = io_counters.get(name)

            address_list = []
            for addr in addrs:
                address_list.append(
                    {
                        "family": self._get_address_family(addr.family),
                        "address": addr.address,
                        "netmask": addr.netmask,
                        "broadcast": addr.broadcast,
                    }
                )

            interfaces.append(
                NetworkInterfaceInfo(
                    name=name,
                    is_up=getattr(stats, 'isup', False) if stats else False,
                    speed_mbps=getattr(stats, 'speed', 0) if stats else 0,
                    mtu=getattr(stats, 'mtu', 0) if stats else 0,
                    addresses=address_list,
                    bytes_sent_gb=self._bytes_to_gb(io.bytes_sent) if io else 0,
                    bytes_recv_gb=self._bytes_to_gb(io.bytes_recv) if io else 0,
                    packets_sent=io.packets_sent if io else 0,
                    packets_recv=io.packets_recv if io else 0,
                    errors_in=io.errin if io else 0,
                    errors_out=io.errout if io else 0,
                    drops_in=io.dropin if io else 0,
                    drops_out=io.dropout if io else 0,
                )
            )

        return interfaces

    def _get_address_family(self, family: int) -> str:
        family_map = {
            socket.AF_INET: "IPv4",
            socket.AF_INET6: "IPv6",
            psutil.AF_LINK: "MAC",
        }
        return family_map.get(family, f"Unknown({family})")

    def _bytes_to_gb(self, bytes_value: int) -> float:
        return round(bytes_value / (1024**3), 4)

    def get_hostname(self) -> str:
        return socket.gethostname()

    def get_total_io(self) -> Dict[str, Any]:
        io = psutil.net_io_counters()
        return {
            "bytes_sent_gb": self._bytes_to_gb(io.bytes_sent),
            "bytes_recv_gb": self._bytes_to_gb(io.bytes_recv),
            "packets_sent": io.packets_sent,
            "packets_recv": io.packets_recv,
            "errors_in": io.errin,
            "errors_out": io.errout,
            "drops_in": io.dropin,
            "drops_out": io.dropout,
        }

    def get_active_interfaces(self) -> List[NetworkInterfaceInfo]:
        return [iface for iface in self.get_interfaces() if iface.is_up]

    def to_dict(self) -> Dict[str, Any]:
        interfaces = self.get_interfaces()

        return {
            "hostname": self.get_hostname(),
            "total_io": self.get_total_io(),
            "interfaces": [
                {
                    "name": iface.name,
                    "is_up": iface.is_up,
                    "speed_mbps": iface.speed_mbps,
                    "mtu": iface.mtu,
                    "addresses": iface.addresses,
                    "io": {
                        "bytes_sent_gb": iface.bytes_sent_gb,
                        "bytes_recv_gb": iface.bytes_recv_gb,
                        "packets_sent": iface.packets_sent,
                        "packets_recv": iface.packets_recv,
                        "errors_in": iface.errors_in,
                        "errors_out": iface.errors_out,
                        "drops_in": iface.drops_in,
                        "drops_out": iface.drops_out,
                    },
                }
                for iface in interfaces
            ],
            "active_interfaces_count": len([i for i in interfaces if i.is_up]),
        }
