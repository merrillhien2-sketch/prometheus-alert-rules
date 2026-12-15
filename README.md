# prometheus-alert-rules

> Prometheus 告警规则库：63 条规则覆盖 Linux 主机、K8s、MySQL、Redis、Nginx 与站点探测，每条附中文处理建议。

| 项 | 值 |
| --- | --- |
| 角色 | 库与工具 |
| 可见性 | 公开 |
| 主要语言 | Python |
| 规模 | 14 个文件，37 KB |
| 最近提交 | 2026-08-21（共 1 次） |
| 测试 | 无自动化测试 |
| CI | 已配置（.github/workflows/ci.yml） |
| 许可证 | MIT |

## 这是什么

Prometheus 告警规则库：63 条规则覆盖 Linux 主机、K8s、MySQL、Redis、Nginx 与站点探测，每条附中文处理建议。

仓库自述：Prometheus alert rules library: 63+ production-ready alerting rules covering Linux, K8s, MySQL, Redis, Nginx and blackbox probes, with CI validation

当前状态：库与工具。按对应角色规则维护。

## 快速开始

```bash
promtool check rules rules/*.yml
# 将 rules/*.yml 加入 Prometheus 的 rule_files 配置后 reload
```

## 结构

```
prometheus-alert-rules/
├── LICENSE
├── Makefile
├── README.md
├── examples   # 示例
├── rules   # 告警规则
├── scripts   # 脚本
```

## 测试与已知限制

- 测试：无自动化测试
- CI：已配置（.github/workflows/ci.yml）
- 已知限制：
  - 规则依赖对应的 exporter（node_exporter、mysqld_exporter 等），未部署则规则不会触发。
  - 仓库没有测试，改动后无法自动验证。
  - 仅 1 次提交，没有开发历史，问题定位缺少上下文。

## 许可与出处

许可证：MIT。

本仓库为本人原创实现，采用上面的许可证。

