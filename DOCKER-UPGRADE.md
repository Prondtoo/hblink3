# Docker 升级核对单

基线 6faf267，上游 08de795。合入默认分支会发布 latest。先独立验证，生产使用固定摘要。
仓库 docker-compose.yml 是历史示例，不能覆盖服务器现有 Compose。

## 本地复验

    docker build --no-cache -t hblink3:candidate .
    docker run --rm --network none -v "$PWD/tests:/opt/hblink3/tests:ro" -v "$PWD/tools:/opt/hblink3/tools:ro" --entrypoint python hblink3:candidate -m unittest discover -s tests
    trivy image --scanners vuln --severity HIGH,CRITICAL --exit-code 1 hblink3:candidate

发布前刷新漏洞库并扫描实际发布镜像。定期更新基础镜像摘要。
已验证 linux/amd64。只安装二进制轮子，其他架构须独立验证。
镜像仅包含 bridge 运行文件。旧工具在 archive 下，不随镜像发布。
UID 54000 对应用目录无写权限，启用别名下载时应另挂可写目录。

## 切换前

- 安全备份 Compose、配置、规则及权限，记录运行镜像 ID 和 RepoDigest，保留旧镜像。
- 保留 host 网络、系统名称、端口及原挂载。配置和规则建议挂载为只读，规则是可执行 Python。
- 旧 MASTER 和 PEER 在内存中映射为 SERVER 和 OUTBOUND，空绑定地址延续 IPv4 全接口行为。
  MAX_PEERS 对应 MAX_REPEATERS，MASTER_IP 和 MASTER_PORT 对应 SERVER_IP 和 SERVER_PORT。
  保持默认 HBP 密码登录，确认所有接入端支持。不要开启免认证 DMRC。
- 报告从 pickle 变为逐行 JSON。确认监控端兼容，单独允许 127.0.0.1 时仅监听回环。
- 核对防火墙和接入白名单。当前 /tmp/hblink.log 与 /opt/hblink3/hblink.log 挂载不一致。
  先用 docker logs 核验，若需要文件轮转，挂载可写日志目录并单独调整配置。
- 用独立测试身份和端口验证上联注册、两条桥接的双向通话、时隙、断线重连和监控。
  避免用生产身份同时登录。未通过前不切换。

## 维护窗口

在原 Compose 目录只修改 hblink3 的 image 为已验证摘要。预拉镜像，
运行 docker compose config --quiet，再执行 docker compose up -d --no-deps hblink3。
该操作会短暂中断转发。检查容器状态、日志、上下联注册及实际通话。
异常时恢复原 Compose 和配置，将 hblink3 指向记录的旧摘要，
执行 docker compose up -d --no-deps --pull never hblink3，再次核验。
不要执行整个项目的 down 或清理旧镜像。
