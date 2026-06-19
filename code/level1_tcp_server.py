"""Level 1 · TCP 回声服务端（对应第 05 章 socket / 四元组）

运行：
    python3 level1_tcp_server.py
然后另开一个终端运行 level1_tcp_client.py。

观察建议：
    ss -tnp | grep 9000        # Linux：看这条连接的四元组和状态
    用 Wireshark 抓 9000 端口   # 能亲眼看到 TCP 三次握手 SYN/SYN-ACK/ACK
"""
import socket

HOST, PORT = "0.0.0.0", 9000

# AF_INET = IPv4, SOCK_STREAM = TCP
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
# 允许端口快速重用，方便反复重启调试
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind((HOST, PORT))
s.listen()
print(f"[server] 正在 {PORT} 端口监听... (Ctrl+C 退出)")

try:
    while True:
        conn, addr = s.accept()                  # 阻塞等待客户端连接
        print(f"[server] 来自 {addr} 的连接")     # addr = (对端IP, 对端端口)
        data = conn.recv(1024)                   # 收数据
        print(f"[server] 收到: {data!r}")
        conn.sendall(data)                       # 原样回送（回声）
        conn.close()
except KeyboardInterrupt:
    print("\n[server] 已退出")
finally:
    s.close()
