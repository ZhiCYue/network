#!/usr/bin/env bash
# Level 5 · 用 Linux 网络命名空间搭"两主机 + 一交换机"拓扑（对应第 03、07 章）
#
# 仅限 Linux！在一台机器里造出两个独立虚拟主机(h1/h2)，用虚拟网线(veth)
# 接到一个虚拟网桥(br0 = 软件交换机)上，验证第 07 章"同网段二层直达"。
#
# 运行：   sudo bash level5_netns_topo.sh
# 清理：   sudo bash level5_netns_topo.sh clean
#
# macOS 用户：本脚本不可用，请改用 Linux 虚拟机/容器，或 Mininet：
#            sudo mn --topo single,2 --test pingall
set -e

cleanup() {
    echo "[*] 清理拓扑..."
    ip netns del h1 2>/dev/null || true
    ip netns del h2 2>/dev/null || true
    ip link del br0 2>/dev/null || true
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

echo "[*] 创建两台虚拟主机 h1, h2 和一个软件交换机 br0"
ip netns add h1
ip netns add h2
ip link add br0 type bridge
ip link set br0 up

echo "[*] 给每台主机拉一根虚拟网线(veth)接到网桥"
ip link add v1 type veth peer name v1b
ip link add v2 type veth peer name v2b
ip link set v1 netns h1
ip link set v2 netns h2
ip link set v1b master br0 && ip link set v1b up
ip link set v2b master br0 && ip link set v2b up

echo "[*] 配置同网段 IP：h1=10.0.0.1/24, h2=10.0.0.2/24"
ip netns exec h1 ip addr add 10.0.0.1/24 dev v1
ip netns exec h1 ip link set v1 up
ip netns exec h1 ip link set lo up
ip netns exec h2 ip addr add 10.0.0.2/24 dev v2
ip netns exec h2 ip link set v2 up
ip netns exec h2 ip link set lo up

echo
echo "[*] 见证奇迹：h1 ping h2（数据经软件交换机 br0 转发）"
ip netns exec h1 ping -c 3 10.0.0.2

echo
echo "[*] 查看 h1 学到的 ARP 表（h2 的 IP->MAC，对应第 02 章）"
ip netns exec h1 ip neigh

echo
echo "完成。清理请运行：  sudo bash level5_netns_topo.sh clean"
echo "进阶：再加一个 netns 当路由器、配两个网段、开启 ip_forward，即可复现第 07 章的跨网段转发。"
