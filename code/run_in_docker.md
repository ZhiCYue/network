# 在 macOS/Windows 上用 Docker 跑 netns 拓扑脚本

`level5_netns_topo.sh`（同网段）和 `level5b_netns_router.sh`（跨网段+软件路由器）
依赖 **Linux 网络命名空间**，macOS/Windows 上没有。最省事的办法是起一个 Linux 容器来跑。

> 其余练习（Level 1~4）在你本机直接跑即可，不需要 Docker。

## 0. 前置条件

安装 **Docker Desktop**（macOS）：
```bash
brew install --cask docker      # 或去 docker.com 下载
# 装完后打开一次 Docker Desktop，等鲸鱼图标变绿（daemon 起来）
docker version                  # 能打印 Server 版本即就绪
```

## 1. 最快路线（一条命令进容器）

在仓库的 `code/` 目录下执行：
```bash
cd 网络学习文档/code

docker run -it --rm --privileged \
  -v "$PWD":/code -w /code \
  ubuntu:22.04 bash
```

参数说明：
- `--privileged`：**必须**。netns / veth / iptables 需要内核权限，普通容器没有。
- `-v "$PWD":/code`：把当前 `code/` 目录挂进容器的 `/code`，这样能直接用脚本。
- `-w /code`：进去就在 `/code` 目录。
- `--rm`：退出即删容器（脚本和文件在你宿主机上，不会丢）。

## 2. 容器里装依赖并运行

进入容器后（提示符变成 `root@xxxx:/code#`）：
```bash
apt-get update -qq
apt-get install -y -qq iproute2 iputils-ping traceroute  # netns/ping/traceroute 工具

# 同网段拓扑（第 03/07 章）
bash level5_netns_topo.sh

# 跨网段 + 软件路由器（第 04/06/07 章）
bash level5b_netns_router.sh
bash level5b_netns_router.sh nat        # 额外演示 NAT
bash level5b_netns_router.sh clean      # 清理
```

> 容器里你就是 root，脚本里的 `sudo` 可省略，直接 `bash xxx.sh` 即可
> （脚本用 `set -e`，遇错会停；`sudo` 在容器里通常没装也没必要）。

## 3. 观察 MAC 逐跳改写（开第二个终端）

`level5b` 会提示用 `tcpdump` 抓两段链路对比 MAC。需要在**同一个容器**里再开一个 shell：

```bash
# 新开一个宿主机终端，找到容器名/ID
docker ps                                  # 看 CONTAINER ID 或 NAMES

# 进入同一个容器
docker exec -it <容器ID> bash

# 容器内装 tcpdump 后抓包
apt-get install -y -qq tcpdump
ip netns exec r1 tcpdump -e -n -i r1h1     # h1<->路由器 这段
# 另一个终端再开一个 docker exec：
ip netns exec r1 tcpdump -e -n -i r1h2     # 路由器<->h2 这段
```

对比两段抓到的帧：**源/目的 MAC 整对都变了，但 IP 不变**——第 07 章铁律的实证。

## 4. 退出与清理

```bash
# 容器内：先清理 netns（可选，反正容器要删了）
bash level5b_netns_router.sh clean
exit            # 退出容器；因为加了 --rm，容器自动删除
```

宿主机上的代码文件不受影响。

## 5. 常见问题

| 现象 | 原因 / 解决 |
|------|-------------|
| `Cannot connect to the Docker daemon` | Docker Desktop 没启动，打开它等图标变绿 |
| `ip: command not found` | 没装 iproute2：`apt-get install -y iproute2` |
| `Operation not permitted` 建 netns | 忘了 `--privileged`，退出重新 `docker run --privileged ...` |
| `traceroute: command not found` | `apt-get install -y traceroute`（脚本已做容错提示） |
| 想保留容器反复用 | 去掉 `--rm`，并 `docker start -ai <容器ID>` 重新进入 |

## 6. 备选：Multipass 轻量 Linux 虚拟机

不想用 Docker，可以用 Canonical 的 Multipass 起一个完整 Ubuntu：
```bash
brew install multipass
multipass launch --name net 22.04
multipass mount 网络学习文档/code net:/home/ubuntu/code   # 挂载代码
multipass shell net
# VM 内：
sudo apt update && sudo apt install -y iproute2 iputils-ping traceroute tcpdump
cd code && sudo bash level5b_netns_router.sh
```

VM 方式更接近真实 Linux 主机，适合想顺便练 Mininet（`sudo apt install mininet`）的人。
