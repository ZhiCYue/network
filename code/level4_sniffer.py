"""Level 4 · 抓包并逐层解析（对应第 02、05 章"封装"）

每个包都被拆成 二层(MAC) -> 三层(IP) -> 四层(TCP/UDP/ICMP)，
把第 05 章那张"逐层封装"的图变成真实输出。

运行（需管理员权限）：
    sudo python3 level4_sniffer.py
    sudo python3 level4_sniffer.py 20        # 抓 20 个包

依赖：pip3 install scapy
"""
import sys

try:
    from scapy.all import sniff
except ImportError:
    sys.exit("请先安装 scapy：pip3 install scapy")


def show(pkt):
    if pkt.haslayer("IP"):
        eth = pkt.getlayer("Ether")
        ip = pkt.getlayer("IP")
        proto = ip.payload.name or "?"          # TCP / UDP / ICMP ...
        src_mac = eth.src if eth else "?"
        dst_mac = eth.dst if eth else "?"
        print(f"[二层] {src_mac} -> {dst_mac} | "
              f"[三层] {ip.src} -> {ip.dst} | [四层] {proto}")


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print(f"开始抓包（{count} 个），随便上上网产生流量... Ctrl+C 可中断")
    sniff(prn=show, count=count, store=False)
