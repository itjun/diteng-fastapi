# 系统状态服务

基于 FastAPI 的系统状态监控服务，提供 CPU、内存、磁盘、网络等实时状态信息。

## 快速开始

```bash
# 安装依赖（自动检测并安装缺失组件）
python3 main.py
```

服务启动后访问: http://localhost:8000/services/sysstat

## API 接口

### GET /services/sysstat

获取系统状态信息。

**响应示例:**

```json
{
  "cpu": {
    "usage_percent": 25.5
  },
  "load_avg": {
    "load_1min": 1.25,
    "load_5min": 1.10,
    "load_15min": 0.95
  },
  "memory": {
    "total_gb": 31.91,
    "used_gb": 12.34,
    "available_gb": 19.57,
    "usage_percent": 38.7
  },
  "disk": {
    "total_gb": 476.94,
    "used_gb": 156.78,
    "available_gb": 320.16,
    "usage_percent": 32.87
  },
  "disk_io": {
    "read_bytes_per_sec": 12.34,
    "write_bytes_per_sec": 5.67
  },
  "network": [
    {
      "interface": "eth0",
      "bytes_sent": 1234567890,
      "bytes_recv": 9876543210
    }
  ],
  "inner_ip": "192.168.1.100",
  "timestamp": "2026-04-06T12:30:45.123456"
}
```

## 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| cpu.usage_percent | float | CPU 使用率 (%) |
| load_avg.load_1min | float | 1分钟系统负载 |
| load_avg.load_5min | float | 5分钟系统负载 |
| load_avg.load_15min | float | 15分钟系统负载 |
| memory.total_gb | float | 总内存 (GB) |
| memory.used_gb | float | 已使用内存 (GB) |
| memory.available_gb | float | 可用内存 (GB) |
| memory.usage_percent | float | 内存使用率 (%) |
| disk.total_gb | float | 总磁盘空间 (GB) |
| disk.used_gb | float | 已使用磁盘空间 (GB) |
| disk.available_gb | float | 可用磁盘空间 (GB) |
| disk.usage_percent | float | 磁盘使用率 (%) |
| disk_io.read_bytes_per_sec | float | 磁盘读取速度 (MB/s) |
| disk_io.write_bytes_per_sec | float | 磁盘写入速度 (MB/s) |
| network | array | 网络接口状态列表 |
| inner_ip | string | 物理网卡内网 IP |
| timestamp | string | 数据采集时间 |

## 依赖

- fastapi
- pydantic
- psutil
- uvicorn

> 依赖缺失时会自动安装。

## 配置

服务默认运行在 `0.0.0.0:8000`，可在 `main.py` 末尾修改。
