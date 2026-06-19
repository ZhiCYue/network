"""Level 3 · 迷你 ping（对应第 04 章 ICMP）

自己构造一个 IP + ICMP 包发出去，等回包。需要管理员权限：
    sudo python3 level3_myping.py 8.8.8.8

依赖：pip3 install scapy
"""
import sys

try:
    from scapy.all import IP, ICMP, sr1
except ImportError:
    sys.exit("请先安装 scapy：pip3 install scapy")


def myping(target: str, count: int = 4):
    print(f"PING {target} （自己构造 ICMP 包）")
    for seq in range(count):
        pkt = IP(dst=target) / ICMP()              # 拼一个 IP+ICMP 回显请求
        reply = sr1(pkt, timeout=2, verbose=0)     # 发送并等一个回包
        if reply is None:
            print(f"  seq={seq}  请求超时")
        else:
            # reply.ttl 是回包的 TTL，可粗略反推对方距离/系统
            print(f"  seq={seq}  来自 {reply.src}  TTL={reply.ttl}")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "8.8.8.8"
    myping(target)
