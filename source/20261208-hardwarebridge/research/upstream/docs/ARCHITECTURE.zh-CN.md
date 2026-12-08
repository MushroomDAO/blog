# AI 持续开发闭环

主机 AI 修改代码→在目标项目编译和测试→本地批准精确摘要→固定证书 HTTPS→CoreS3→USB→目标设备。兼容运行时返回真实 DLOG build ID、USB 会话和一次性 nonce，CoreS3 校验隐藏只读 4MiB 候选，上传稀疏页仍验证完整磁盘。收到新版本回执才提交 current/previous。不确定时持久化 pending/INTENT，只读 reconcile，不盲目重启；只有响应正常的目标可回滚到已批准版本。

SQLite 租约仅协调同一可信主机；不是分布式锁。物理 STOP 优先。PSRAM 断电丢失，没有独立硬复位或任意 BIOS 控制。保留备用恢复介质。

DAICAT01、DSDNEXT2、DLOG 是现有兼容目标协议。目标系统、选择器和构建测试环境需另行提供；旧 prepare 明确拒绝，避免声称可编译不存在的目标。Linux 计划采用独立外部启动、受限部署 agent、原子应用版本、健康检查、回滚、Wi-Fi/SSH 传输与 CoreS3 备用控制；普通 S3 需 BSP 适配。目前均未验收。
