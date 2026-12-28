# 用这套告警规则做 SLO 与错误预算

告警规则只回答「某项指标有没有越线」，SLO 回答「这个月还剩多少容错额度」。本文件给出一套可直接落到 Prometheus 的 SLI/SLO 写法，以及和 `alertmanager/routes.yml` 的衔接方式。

## 1. SLI 与 SLO 定义

以站点可用性为例：

- SLI：HTTP 探测成功率 = `1 - (probe_success == 0 的采样数 / 总采样数)`，采样间隔 1m。
- SLO：30 天滚动窗口可用性 99.9%，对应错误预算 0.1%，即 30 天最多 43.2 分钟不可用。

记录规则（放到 `rules/slo-recording.yml` 并在 `prometheus.yml` 中加载）：

```yaml
groups:
  - name: slo
    interval: 1m
    rules:
      - record: slo:probe_success_ratio:rate30d
        expr: |
          sum_over_time(probe_success[30d]) / count_over_time(probe_success[30d])
      - record: slo:error_budget_remaining_ratio
        expr: |
          1 - (1 - slo:probe_success_ratio:rate30d) / 0.001
```

## 2. 错误预算与燃烧率

`slo:error_budget_remaining_ratio` 低于 0 表示本月预算耗尽，应冻结非紧急变更，把人力转向稳定性。

多窗口燃烧率告警能区分「短暂抖动」和「持续烧预算」：

```yaml
groups:
  - name: slo-burn-rate
    rules:
      - alert: SloFastBurn
        expr: |
          (1 - sum_over_time(probe_success[1h]) / count_over_time(probe_success[1h])) / 0.001 > 14.4
          and
          (1 - sum_over_time(probe_success[5m]) / count_over_time(probe_success[5m])) / 0.001 > 14.4
        for: 2m
        labels:
          severity: critical
        annotations:
          summary: "错误预算快速消耗 ({{ $labels.instance }})"
          description: "按当前速率约 2 天耗尽 30 天预算，立即止血"
      - alert: SloSlowBurn
        expr: |
          (1 - sum_over_time(probe_success[6h]) / count_over_time(probe_success[6h])) / 0.001 > 6
          and
          (1 - sum_over_time(probe_success[30m]) / count_over_time(probe_success[30m])) / 0.001 > 6
        for: 15m
        labels:
          severity: warning
        annotations:
          summary: "错误预算慢速消耗 ({{ $labels.instance }})"
          description: "按当前速率约 5 天耗尽 30 天预算，安排专项排查"
```

14.4 与 6 的来历：30 天预算 0.1%，若 1 小时消耗 2% 预算，则 50 小时（约 2 天）耗尽，对应燃速 14.4；若 6 小时消耗 5% 预算，则 120 小时（约 5 天）耗尽，对应燃速 6。

## 3. 与 Alertmanager 的配合

`alertmanager/routes.yml` 已按 `severity` 分级，并把 `critical` 设为 1 小时重复、10 秒聚合，避免同一根因反复呼叫。当 `SloFastBurn` 与 `ProbeFailed` 同时触发时，两者属于同一 instance 的 critical，会被分组合并成一次通知。

## 4. 上线顺序

1. 先部署 exporter 与 `rules/*.yml`，用 `promtool check rules` 和 `promtool test rules` 验证。
2. 观察 7 天，按真实流量基线调整 `NodeCpuHigh`、`NodeMemoryHigh` 等通用阈值。
3. 加 `slo-recording.yml` 与 `slo-burn-rate` 规则，核对错误预算曲线与历史故障是否吻合。
4. 再接入 Alertmanager 路由与抑制，先静默观察一轮，确认没有告警风暴后开启通知。
