"""Level 1 · UDP 客户端（对应第 05 章）

先运行 level1_udp_server.py，再运行本文件：
    python3 level1_udp_client.py
"""
import socket

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
server = ("127.0.0.1", 9001)

s.sendto(b"hello udp", server)               # 直接发，无需先建立连接
s.settimeout(3)                              # 等回包最多 3 秒（UDP 可能丢，不等死）
try:
    data, addr = s.recvfrom(1024)
    print("[udp-client] 服务端回复:", data)
except socket.timeout:
    print("[udp-client] 超时：没收到回复（UDP 不保证送达）")
finally:
    s.close()
