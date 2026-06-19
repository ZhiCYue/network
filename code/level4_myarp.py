"""Level 4 · 手工构造并发送 ARP 请求（对应第 02 章）

自己广播一个"谁是 192.168.1.1？告诉我你的 MAC"，复刻 ARP 的
"广播询问 IP -> 单播回应 MAC"过程。

运行（需管理员权限）：
    sudo python3 level4_myarp.py 192.168.1.1     # 换成你的网关或同网段某 IP

跑完后用 `arp -a` 看，这个 IP->MAC 映射已被系统缓存。

依赖：pip3 install scapy
"""
import sys

try:
    from scapy.all import ARP, Ether, srp
except ImportError:
    sys.exit("请先安装 scapy：pip3 install scapy")


def who_has(target_ip: str):
    # Ether 目的设为广播地址 -> 整个局域网都收到；ARP 询问 target_ip 的 MAC
    pkt = Ether(dst="ff:ff:ff:ff:ff:ff") / ARP(pdst=target_ip)
    ans, _ = srp(pkt, timeout=2, verbose=0)
    if not ans:
        print(f"没有收到 {target_ip} 的 ARP 应答（可能不在线或不在同网段）")
        return
    for _, r in ans:
        print(f"{r.psrc} 的 MAC 是 {r.hwsrc}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("用法：sudo python3 level4_myarp.py <目标IP，如你的网关>")
    who_has(sys.argv[1])
