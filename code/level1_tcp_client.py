"""Level 1 · TCP 客户端（对应第 05 章 socket / 四元组）

先运行 level1_tcp_server.py，再运行本文件：
    python3 level1_tcp_client.py
"""
import socket

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(("127.0.0.1", 9000))        # 连接本机 9000 端口的服务端
s.sendall(b"hello network")
print("[client] 服务端回复:", s.recv(1024))

# 打印四元组：(本地IP, 本地端口) -> (对端IP, 对端端口)
# 这就是第 05 章说的、唯一标识一条连接的"四元组"
print("[client] 四元组:", s.getsockname(), "->", s.getpeername())
s.close()
