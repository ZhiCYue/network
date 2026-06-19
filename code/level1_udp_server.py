"""Level 1 · UDP 回声服务端（对应第 05 章，和 TCP 版对比理解）

运行：
    python3 level1_udp_server.py
然后另开终端运行 level1_udp_client.py。

和 TCP 版对比你会发现 UDP 的特点：
    - 用 SOCK_DGRAM，不需要 listen() / accept() / connect()
    - 无连接：直接用 recvfrom / sendto 收发，每个包自带对端地址
    - 不保证可靠、不保证顺序（这里看不出来，但在丢包网络里就有差别）
"""
import socket

HOST, PORT = "0.0.0.0", 9001

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)   # SOCK_DGRAM = UDP
s.bind((HOST, PORT))
print(f"[udp-server] 正在 {PORT} 端口等待数据报... (Ctrl+C 退出)")

try:
    while True:
        data, addr = s.recvfrom(1024)        # 收到一个数据报，同时拿到来源地址
        print(f"[udp-server] 收到来自 {addr} 的: {data!r}")
        s.sendto(data, addr)                 # 原样回送给来源
except KeyboardInterrupt:
    print("\n[udp-server] 已退出")
finally:
    s.close()
