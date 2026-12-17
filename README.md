# prometheus-alert-rules

一套现成的 Prometheus 告警规则，63 条，按被监控对象分文件：Linux 主机、Kubernetes、MySQL、Redis、Nginx、站点探测（blackbox）和通用规则。每条规则除了 `expr` 和阈值，都在 `annotations` 里写了**中文处理建议**——告警响了之后第一步该查什么，直接写在规则里，不用再去翻 wiki。

分级用 `severity` 标签区分 `critical` 和 `warning`，并配了 `for` 持续时间避免抖动误报。比如"SSL 证书 14 天内过期"是 warning、"证书已过期"是 critical；"探测失败持续 2 分钟"才告警，不是一次超时就响。

<!-- terminal-evidence:start -->
## 运行截图

下图是在仓库目录实际执行验证命令后的终端记录，输出为本次运行结果。

![终端运行证据](docs/screenshots/terminal-evidence.png)
<!-- terminal-evidence:end -->

## 七个规则文件

| 文件 | 覆盖 |
| --- | --- |
| `node-exporter.yml` | 主机 CPU、内存、磁盘、负载 |
| `kubernetes.yml` | K8s 组件与工作负载 |
| `mysql.yml` | MySQL 连接数、慢查询、复制延迟 |
| `redis.yml` | Redis 内存、连接、命中率 |
| `nginx.yml` | Nginx 请求量与错误率 |
| `blackbox.yml` | 站点存活、响应时间、SSL 证书 |
| `general.yml` | 通用规则 |

每条规则的 `description` 都带 `VALUE = {{ $value }}`，告警时能看到触发时的实际数值。

## 用起来

```bash
# 先校验语法
promtool check rules rules/*.yml

# 或跑仓库自带的校验脚本
make validate

# 加入 Prometheus 配置
# prometheus.yml 的 rule_files 里加上 rules/*.yml 路径，然后 reload
```

CI 会在每次提交时跑 `promtool check rules`，规则写错了过不了流水线。

## 边界

- 规则依赖对应的 exporter 已经部署并在采集（node_exporter、mysqld_exporter、redis_exporter 等），没部署的指标不会触发告警。
- 阈值是通用经验值，不是为某个具体业务调过的——上线前应按自己的流量基线调整，否则容易告警风暴或漏报。
- `annotations` 里的处理建议是排查起点，不是完整预案；复杂故障仍需结合具体环境判断。

## 许可

MIT。
