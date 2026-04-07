"""系统状态监控服务"""
import subprocess
import sys
import socket
from datetime import datetime


def _install_and_import(module_name: str, package_name: str | None = None):
    """尝试导入模块，失败则自动安装"""
    try:
        __import__(module_name)
    except ImportError:
        pkg = package_name or module_name
        print(f"[INFO] 正在安装缺失组件: {pkg}")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--break-system-packages", pkg])
        # 重新导入
        globals()[module_name] = __import__(module_name)


# 自动安装缺失组件
_install_and_import("fastapi")
_install_and_import("pydantic")
_install_and_import("psutil")
_install_and_import("uvicorn")

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="系统状态服务")


class CpuInfo(BaseModel):
    usage_percent: float


class LoadAvg(BaseModel):
    load_1min: float
    load_5min: float
    load_15min: float


class MemoryInfo(BaseModel):
    total_gb: float
    used_gb: float
    available_gb: float
    usage_percent: float


class DiskInfo(BaseModel):
    total_gb: float
    used_gb: float
    available_gb: float
    usage_percent: float


class DiskIo(BaseModel):
    read_bytes_per_sec: float
    write_bytes_per_sec: float


class NetworkStatus(BaseModel):
    interface: str
    bytes_sent: int
    bytes_recv: int


class SystemStatus(BaseModel):
    cpu: CpuInfo
    load_avg: LoadAvg
    memory: MemoryInfo
    disk: DiskInfo
    disk_io: DiskIo
    network: list[NetworkStatus]
    inner_ip: str
    timestamp: str


def get_cpu_usage() -> float:
    """获取 CPU 使用率"""
    try:
        import psutil
        return psutil.cpu_percent(interval=0.1)
    except Exception:
        return 0.0


def get_load_average() -> tuple[float, float, float]:
    """获取系统负载"""
    try:
        import psutil
        load = psutil.getloadavg()
        return load[0], load[1], load[2]
    except Exception:
        return 0.0, 0.0, 0.0


def get_memory_info() -> dict:
    """获取内存信息"""
    try:
        import psutil
        mem = psutil.virtual_memory()
        total_gb = mem.total / (1024 ** 3)
        used_gb = mem.used / (1024 ** 3)
        available_gb = mem.available / (1024 ** 3)
        return {
            "total_gb": round(total_gb, 2),
            "used_gb": round(used_gb, 2),
            "available_gb": round(available_gb, 2),
            "usage_percent": mem.percent
        }
    except Exception:
        return {"total_gb": 0, "used_gb": 0, "available_gb": 0, "usage_percent": 0}


def get_disk_info() -> dict:
    """获取磁盘信息"""
    try:
        import psutil
        disk = psutil.disk_usage('/')
        total_gb = disk.total / (1024 ** 3)
        used_gb = disk.used / (1024 ** 3)
        available_gb = disk.free / (1024 ** 3)
        return {
            "total_gb": round(total_gb, 2),
            "used_gb": round(used_gb, 2),
            "available_gb": round(available_gb, 2),
            "usage_percent": disk.percent
        }
    except Exception:
        return {"total_gb": 0, "used_gb": 0, "available_gb": 0, "usage_percent": 0}


def get_disk_io() -> dict:
    """获取磁盘 IO 信息"""
    try:
        import psutil
        io_before = psutil.disk_io_counters()
        import time
        time.sleep(0.5)
        io_after = psutil.disk_io_counters()

        read_bytes_per_sec = (io_after.read_bytes - io_before.read_bytes) * 2
        write_bytes_per_sec = (io_after.write_bytes - io_before.write_bytes) * 2

        return {
            "read_bytes_per_sec": round(read_bytes_per_sec / (1024 ** 2), 2),
            "write_bytes_per_sec": round(write_bytes_per_sec / (1024 ** 2), 2)
        }
    except Exception:
        return {"read_bytes_per_sec": 0, "write_bytes_per_sec": 0}


def get_network_status() -> list[dict]:
    """获取网络状态"""
    try:
        import psutil
        net_io = psutil.net_io_counters(pernic=True)
        result = []
        for interface, stats in net_io.items():
            result.append({
                "interface": interface,
                "bytes_sent": stats.bytes_sent,
                "bytes_recv": stats.bytes_recv
            })
        return result
    except Exception:
        return []


def get_inner_ip() -> str:
    """获取物理网卡的实际内网 IP（排除虚拟网卡和回环地址）"""
    try:
        import psutil
        # 常见虚拟网卡前缀
        virtual_prefixes = ("docker", "veth", "br-", "flannel", "cni0", "weave", "tailscale", "tun")
        for iface_name, addrs in psutil.net_if_addrs().items():
            if iface_name == "lo":
                continue
            if any(iface_name.startswith(p) for p in virtual_prefixes):
                continue
            for addr in addrs:
                if addr.family.name == "AF_INET":  # IPv4
                    return addr.address
        # 回退：使用 hostname -I 的第一个 IP
        result = subprocess.run(["hostname", "-I"], capture_output=True, text=True, check=True)
        return result.stdout.strip().split()[0] if result.stdout.strip() else "unknown"
    except Exception:
        return "unknown"


@app.get("/services/sysstat", response_model=SystemStatus)
def get_system_status():
    """
    返回系统状态信息
    """
    load = get_load_average()

    return SystemStatus(
        cpu=CpuInfo(usage_percent=get_cpu_usage()),
        load_avg=LoadAvg(
            load_1min=round(load[0], 2),
            load_5min=round(load[1], 2),
            load_15min=round(load[2], 2)
        ),
        memory=MemoryInfo(**get_memory_info()),
        disk=DiskInfo(**get_disk_info()),
        disk_io=DiskIo(**get_disk_io()),
        network=[NetworkStatus(**n) for n in get_network_status()],
        inner_ip=get_inner_ip(),
        timestamp=datetime.now().isoformat()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
