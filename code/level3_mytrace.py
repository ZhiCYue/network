"""Level 3 · 迷你 traceroute（对应第 07 章 TTL 逐跳递减）

故意把 TTL 设成 1,2,3...，每台路由器把 TTL 减到 0 时会回一个"超时"消息，
从而暴露自己——这正是第 07 章"TTL 每跳减 1"的代码实证。

运行（需管理员权限）：
    sudo python3 level3_mytrace.py 8.8.8.8

依赖：pip3 install scapy
"""
import sys

try:
    from scapy.all import IP, ICMP, sr1
except ImportError:
    sys.exit("请先安装 scapy：pip3 install scapy")


def mytrace(target: str, max_hops: int = 30):
    print(f"traceroute 到 {target}，最多 {max_hops} 跳：")
    for ttl in range(1, max_hops + 1):
        pkt = IP(dst=target, ttl=ttl) / ICMP()        # 关键：逐步增大 TTL
        reply = sr1(pkt, timeout=2, verbose=0)
        if reply is None:
            print(f"  {ttl:2}  *  (超时)")
        elif reply.type == 0:                          # type 0 = echo-reply -> 到达终点
            print(f"  {ttl:2}  {reply.src}  ← 到达目标")
            break
        else:                                          # type 11 = time-exceeded -> 中途某路由器
            print(f"  {ttl:2}  {reply.src}")


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "8.8.8.8"
    mytrace(target)
