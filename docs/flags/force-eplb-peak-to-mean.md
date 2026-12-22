---
title: force_eplb_peak_to_mean
---

# `force_eplb_peak_to_mean`

> 配合 `enable_force_eplb` 的合成路由，指定每个 EP rank 最大路由分配数与均值之比的目标值，用于性能上限分析。

| 属性 | 值 |
|---|---|
| 类型 | `float` |
| 默认值 | `1.0` |
| 状态 | ✅ active |
| 引入版本 | main（v0.34.0rc1 尚无） |
| 适用 | 专家并行 + MoE 模型 |

## 用法

```bash
vllm serve <moe-model> \
  --enable-expert-parallel \
  --additional-config='{"enable_force_eplb": true, "force_eplb_peak_to_mean": 1.5}'
```

## 机制

- 取值即「最大/均值」的目标比；`1.0` 表示合成路由接近完全均衡。
- 取值 > 1 时**必须同时开启 `enable_force_eplb`**，否则报错。

## 注意事项

!!! danger "仅用于性能上限分析，禁止用于生产"
    该键服务于合成路由下的性能上限测量，模型输出**不可用于精度评估**。

- 要求专家并行 + MoE 模型。
- 要求固定线性专家放置：**未开 EPLB、未用 `mix_placement`**。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ◻️ 未见官方说明 |

该键只服务于性能上限分析（合成路由），不是可用于生产的功能开关；混部与 PD 分离场景下没有实际意义，欢迎补充实测结论。


<!-- DEPLOY_END -->

## 相关开关

- [`enable_force_eplb`](enable-force-eplb.md) — 合成 MoE 路由总开关
- [`eplb_config`](eplb-config.md) — EPLB 子配置
- [`mix_placement`](mix-placement.md) — 混合放置（与本键互斥）
