# Prometheus Alert Rules

生产环境验证过的 Prometheus 告警规则库，覆盖 Linux 主机、Kubernetes、MySQL、Redis、Nginx、站点探测等 7 大类共 **60+ 条告警规则**，每条规则附带中文告警描述与处理建议。

## 规则总览

| 分类 | 文件 | 规则数 | 覆盖内容 |
|------|------|--------|----------|
| 主机监控 | `rules/node-exporter.yml` | 12 | CPU/内存/磁盘/IO/网络/宕机 |
| Kubernetes | `rules/kubernetes.yml` | 12 | Pod/Deployment/Node/PVC/HPA |
| MySQL | `rules/mysql.yml` | 9 | 宕机/连接数/慢查询/主从延迟 |
| Redis | `rules/redis.yml` | 8 | 宕机/内存/驱逐/拒绝连接 |
| Nginx | `rules/nginx.yml` | 7 | 5xx 错误率/延迟/QPS 异常 |
| 站点探测 | `rules/blackbox.yml` | 7 | HTTP 探测/证书过期/延迟 |
| 通用 | `rules/general.yml` | 8 | Target 掉线/作业抓取失败 |

## 快速使用

### 方式一：直接挂载规则目录

在 `prometheus.yml` 中引用：

```yaml
rule_files:
  - /etc/prometheus/rules/*.yml
```

将本仓库 `rules/` 目录内容复制到 `/etc/prometheus/rules/`，重启 Prometheus 即可生效。

### 方式二：使用示例配置

参考 `examples/prometheus.yml`，包含 node_exporter、blackbox_exporter、mysql_exporter、redis_exporter 的完整抓取配置。

## 本地校验

使用内置校验脚本检查规则文件语法与结构（无需安装 Prometheus）：

```bash
python scripts/validate_rules.py
```

校验内容包括：

- YAML 语法合法性
- `groups` / `alerts` 结构完整性
- 告警名称唯一性
- `expr` 表达式非空、括号匹配
- `labels.severity` 取值合法（critical / warning / info）
- `annotations.summary` 与 `annotations.description` 必填

## 使用 promtool 校验（可选）

如果本地已安装 Prometheus：

```bash
promtool check rules rules/*.yml
```

## 告警分级说明

| 级别 | 含义 | 通知渠道建议 |
|------|------|--------------|
| `critical` | 服务不可用、数据丢失风险 | 电话 + 短信 + IM |
| `warning` | 指标异常，需要关注 | IM 群 |
| `info` | 提示性信息 | 邮件/IM 记录 |

## 告警接收模板建议

```yaml
- name: ops-webhook
  webhook_configs:
    - url: http://alertmanager-webhook:8080/dingtalk/send
      send_resolved: true
```

## CI 集成

本仓库自带 GitHub Actions 工作流（`.github/workflows/ci.yml`），每次提交自动执行规则校验，保证规则文件始终可用。

## 目录结构

```
prometheus-alert-rules/
├── rules/                    # 告警规则（按组件分类）
├── examples/                 # Prometheus 示例配置
├── scripts/                  # 本地校验脚本
└── .github/workflows/        # CI 自动校验
```

## License

MIT
