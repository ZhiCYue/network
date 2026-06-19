# 配套代码：用程序理解网络

本目录是 [第 08b 章《编程实践》](../08b-编程实践-用代码理解网络.md) 的可运行代码。
每个文件都能直接用 `python3` 跑，建议**对照章节图边读边跑**。

## 环境准备

```bash
python3 --version            # 建议 3.8+

# Level 1~2、Level 5 的模拟：标准库自带，无需安装、无需权限
# Level 3~4（造包/抓包）：需要 Scapy + 管理员权限
pip3 install -r requirements.txt
```

## 文件清单与运行方式

| 文件 | 对应章节 | 运行 | 需要 sudo |
|------|----------|------|:---:|
| `level1_tcp_server.py` / `level1_tcp_client.py` | 第05章 socket/四元组 | 先跑 server，另开终端跑 client | ✗ |
| `level1_udp_server.py` / `level1_udp_client.py` | 第05章 UDP 对比 | 同上 | ✗ |
| `level2_subnet.py` | 第06章 子网/同网段判断 | `python3 level2_subnet.py` | ✗ |
| `level3_myping.py` | 第04章 ICMP | `sudo python3 level3_myping.py 8.8.8.8` | ✓ |
| `level3_mytrace.py` | 第07章 TTL 逐跳 | `sudo python3 level3_mytrace.py 8.8.8.8` | ✓ |
| `level4_sniffer.py` | 第02/05章 封装 | `sudo python3 level4_sniffer.py` | ✓ |
| `level4_myarp.py` | 第02章 ARP | `sudo python3 level4_myarp.py 192.168.1.1` | ✓ |
| `level5_mini_switch.py` | 第03章 交换机转发 | `python3 level5_mini_switch.py` | ✗（纯模拟） |
| `level5_netns_topo.sh` | 第03/07章 同网段拓扑 | `sudo bash level5_netns_topo.sh`（**仅 Linux**） | ✓ |
| `level5b_netns_router.sh` | 第04/06/07章 跨网段+软件路由器 | `sudo bash level5b_netns_router.sh`（**仅 Linux**） | ✓ |

## 推荐顺序

```
1) level1_*  →  亲手建立 TCP/UDP 连接，用 Wireshark 抓 9000 端口看三次握手
2) level2    →  把"同网段判断"写成代码
3) level3    →  自己的 ping / traceroute，玩 TTL 看沿途路由器
4) level4    →  抓包看"封装"、手发 ARP
5) level5    →  模拟交换机逻辑 + (Linux) 用命名空间搭真实拓扑
```

## 平台说明

- **macOS / Linux / Windows**：Level 1、2、5(模拟) 通用。
- **Scapy（Level 3、4）**：macOS/Linux 需 `sudo`；Windows 需以管理员身份运行并装 Npcap。
- **`level5_netns_topo.sh` / `level5b_netns_router.sh` 仅 Linux**。macOS/Windows 用户
  请按 [`run_in_docker.md`](run_in_docker.md) 用 Docker 容器运行，或用 Linux 虚拟机 / Mininet。

> ⚠️ 造包/抓包只在你**有权操作的网络**里练习。
