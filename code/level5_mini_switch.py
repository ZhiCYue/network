"""Level 5 · 迷你"学习型交换机"（对应第 03 章）

纯模拟，无需权限/真实网卡。直接运行：
    python3 level5_mini_switch.py

它把第 03 章的三动作翻译成代码：
    ① 学习：记下"源 MAC 来自哪个端口"
    ② 查表：目标 MAC 在表里 -> 精准转发
    ③ 泛洪：查不到目标 或 广播帧 -> 发往除入口外所有端口
"""

BROADCAST = "ff:ff:ff:ff:ff:ff"


class Frame:
    """一个极简的以太网帧（只保留源/目的 MAC）。"""
    def __init__(self, src_mac, dst_mac):
        self.src_mac = src_mac
        self.dst_mac = dst_mac


class Switch:
    def __init__(self, ports):
        self.ports = ports        # 端口列表，如 [1, 2, 3]
        self.mac_table = {}       # MAC 地址表： MAC -> 端口

    def receive(self, frame: Frame, in_port: int):
        # ① 学习
        if self.mac_table.get(frame.src_mac) != in_port:
            print(f"  [学习] {frame.src_mac} 位于端口 {in_port}")
        self.mac_table[frame.src_mac] = in_port

        # ② 查表 / ③ 泛洪
        out = self.mac_table.get(frame.dst_mac)
        if out is not None and frame.dst_mac != BROADCAST:
            print(f"  [转发] {frame.src_mac} -> {frame.dst_mac}：命中，仅发端口 {out}")
        else:
            others = [p for p in self.ports if p != in_port]
            reason = "广播帧" if frame.dst_mac == BROADCAST else "目标未知"
            print(f"  [泛洪] {reason}：发往端口 {others}")


def demo():
    sw = Switch(ports=[1, 2, 3])
    A = "AA:AA:AA:AA:AA:AA"
    B = "BB:BB:BB:BB:BB:BB"
    C = "CC:CC:CC:CC:CC:CC"

    print("A(口1) 第一次发给 B：")
    sw.receive(Frame(A, B), in_port=1)        # 还不知道 B -> 泛洪

    print("B(口2) 回复 A：")
    sw.receive(Frame(B, A), in_port=2)        # 已学到 A -> 精准转发

    print("A(口1) 再次发给 B：")
    sw.receive(Frame(A, B), in_port=1)        # 现在已学到 B -> 精准转发

    print("C(口3) 发一个广播帧：")
    sw.receive(Frame(C, BROADCAST), in_port=3)  # 广播 -> 泛洪

    print("\n最终 MAC 地址表：")
    for mac, port in sw.mac_table.items():
        print(f"  {mac} -> 端口 {port}")


if __name__ == "__main__":
    demo()
