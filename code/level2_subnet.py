"""Level 2 · 子网计算器与"同网段判断"（对应第 06 章）

纯计算，无需权限。运行：
    python3 level2_subnet.py

它复刻了每台主机/路由器发包前做的第一件事：
    把 IP 和掩码做 AND，判断目标在不在同一个网段。
"""
import ipaddress


def describe(cidr: str):
    """打印一个网段的关键信息。"""
    net = ipaddress.ip_network(cidr, strict=False)
    print(f"网段 {cidr}")
    print(f"  网络地址 : {net.network_address}")
    print(f"  广播地址 : {net.broadcast_address}")
    print(f"  子网掩码 : {net.netmask}")
    print(f"  可用主机 : {max(net.num_addresses - 2, 0)} 台")
    print()


def same_subnet(ip_a: str, ip_b: str, prefix: int) -> bool:
    """判断 ip_a 和 ip_b 在 /prefix 掩码下是否同网段。"""
    a = ipaddress.ip_interface(f"{ip_a}/{prefix}")
    return ipaddress.ip_address(ip_b) in a.network


if __name__ == "__main__":
    # 1) 看几个常见网段的信息
    for cidr in ["192.168.1.0/24", "192.168.1.0/25", "10.0.0.0/8"]:
        describe(cidr)

    # 2) 同网段判断 —— 这就是"直达还是交给网关"的决策依据（第 06/07 章）
    print("=== 同网段判断（我的 IP = 192.168.1.10/24）===")
    for target in ["192.168.1.20", "192.168.1.200", "8.8.8.8"]:
        ok = same_subnet("192.168.1.10", target, 24)
        action = "二层直达（走交换机）" if ok else "跨网段（交给默认网关）"
        print(f"  目标 {target:<15} -> 同网段={ok!s:<5} -> {action}")
