#!/usr/bin/env bash
# Level 5b · 跨网段 + 软件路由器（对应第 04、06、07 章）
#
# 仅限 Linux！在一台机器里造出两个【不同网段】的虚拟主机，中间用一个
# 充当【路由器】的命名空间连接，复现第 07 章"跨网段通信"的完整过程：
#
#   h1 (10.0.1.0/24)            r1 (软件路由器)            h2 (10.0.2.0/24)
#   10.0.1.1  <--veth-->  10.0.1.254 | 10.0.2.254  <--veth-->  10.0.2.1
#                          (开启 ip_forward 转发)
#
# 你将亲眼验证第 07 章的三个关键点：
#   ① 跨网段时，主机把包发给【默认网关】，ARP 学到的是【网关的 MAC】而非对端的
#   ② 路由器按路由表转发，每跳【改写 MAC】、【TTL 减 1】
#   ③ (可选)NAT：开启后 h2 看到的源 IP 变成路由器的 IP，而非 h1 的真实 IP
#
# 运行：
#   sudo bash level5b_netns_router.sh           # 搭建并测试
#   sudo bash level5b_netns_router.sh nat        # 额外演示 NAT(SNAT/伪装)
#   sudo bash level5b_netns_router.sh clean      # 清理
#
# macOS 用户：本脚本不可用，请改用 Linux 虚拟机/容器，或 Mininet：
#   sudo mn --topo linear,2    # 然后在 mininet 里手动配不同网段+路由
set -e

cleanup() {
    echo "[*] 清理拓扑..."
    ip netns del h1 2>/dev/null || true
    ip netns del h2 2>/dev/null || true
    ip netns del r1 2>/dev/null || true
    echo "[*] 已清理"
}

if [ "$1" = "clean" ]; then
    cleanup
    exit 0
fi

if [ "$(uname)" != "Linux" ]; then
    echo "本脚本仅支持 Linux。macOS/Windows 请用虚拟机或 Mininet。"
    exit 1
fi

# 若已存在则先清理，保证可重复运行
cleanup 2>/dev/null || true

echo "[*] 1/5 创建命名空间：h1(主机) h2(主机) r1(路由器)"
ip netns add h1
ip netns add h2
ip netns add r1

echo "[*] 2/5 拉两条虚拟网线：h1<->r1 和 h2<->r1"
ip link add h1r1 type veth peer name r1h1   # h1 一端 / r1 一端
ip link add h2r1 type veth peer name r1h2   # h2 一端 / r1 一端
ip link set h1r1 netns h1
ip link set r1h1 netns r1
ip link set h2r1 netns h2
ip link set r1h2 netns r1

echo "[*] 3/5 配置 h1（网段 10.0.1.0/24，网关 = 路由器 10.0.1.254）"
ip netns exec h1 ip addr add 10.0.1.1/24 dev h1r1
ip netns exec h1 ip link set h1r1 up
ip netns exec h1 ip link set lo up
ip netns exec h1 ip route add default via 10.0.1.254   # 默认网关 = 路由器

echo "[*]     配置 h2（网段 10.0.2.0/24，网关 = 路由器 10.0.2.254）"
ip netns exec h2 ip addr add 10.0.2.1/24 dev h2r1
ip netns exec h2 ip link set h2r1 up
ip netns exec h2 ip link set lo up
ip netns exec h2 ip route add default via 10.0.2.254

echo "[*] 4/5 配置 r1（路由器：两条腿分别在两个网段，并开启转发）"
ip netns exec r1 ip addr add 10.0.1.254/24 dev r1h1
ip netns exec r1 ip addr add 10.0.2.254/24 dev r1h2
ip netns exec r1 ip link set r1h1 up
ip netns exec r1 ip link set r1h2 up
ip netns exec r1 ip link set lo up
ip netns exec r1 sysctl -qw net.ipv4.ip_forward=1   # 关键：允许转发,否则它只是台主机

echo "[*] 5/5 测试：h1 ping 跨网段的 h2（数据必须经过路由器 r1）"
ip netns exec h1 ping -c 3 10.0.2.1

echo
echo "================  验证第 07 章的关键点  ================"
echo
echo "【点①】h1 的路由表：去 10.0.2.0 网段要走 default -> 网关 10.0.1.254"
ip netns exec h1 ip route
echo
echo "【点①】h1 的 ARP/邻居表：注意它只学到了【网关 10.0.1.254 的 MAC】，"
echo "        而【没有】h2(10.0.2.1) 的 MAC —— 因为跨网段时帧是发给网关的！"
ip netns exec h1 ip neigh
echo
echo "【点②】路由器 r1 同时拥有两个网段的 ARP（两条腿各自的邻居）："
ip netns exec r1 ip neigh
echo
echo "【点②】traceroute 看跳数：第 1 跳是路由器 10.0.1.254，第 2 跳才是 h2"
ip netns exec h1 traceroute -n -q1 -w1 10.0.2.1 2>/dev/null || \
    echo "    (未装 traceroute，可 apt/yum 安装后重试：traceroute -n 10.0.2.1)"
echo
echo "提示：想抓包看 MAC 逐跳改写，开两个终端分别运行："
echo "    sudo ip netns exec r1 tcpdump -e -n -i r1h1   # 看 h1<->r1 这段的 MAC"
echo "    sudo ip netns exec r1 tcpdump -e -n -i r1h2   # 看 r1<->h2 这段的 MAC"
echo "    对比两段的源/目的 MAC,会发现【整对都变了】,但 IP 不变(第07章铁律)。"

if [ "$1" = "nat" ]; then
    echo
    echo "================  额外演示：NAT / 源地址伪装（第 04 章）  ================"
    echo "[*] 在 r1 上对【从 10.0.1.0/24 出去、经 r1h2】的流量做 MASQUERADE(SNAT)"
    ip netns exec r1 iptables -t nat -A POSTROUTING -s 10.0.1.0/24 -o r1h2 -j MASQUERADE
    echo "[*] 现在 h2 看到的源 IP 会变成路由器的 10.0.2.254，而不是 h1 的 10.0.1.1。"
    echo "    在 h2 开 tcpdump 验证（另开终端）："
    echo "        sudo ip netns exec h2 tcpdump -n -i h2r1 icmp"
    echo "    再从 h1 ping： sudo ip netns exec h1 ping -c 2 10.0.2.1"
    echo "    你会看到 tcpdump 里的源地址是 10.0.2.254（被 NAT 改写),印证第07章 NAT。"
fi

echo
echo "完成。清理请运行：  sudo bash level5b_netns_router.sh clean"
