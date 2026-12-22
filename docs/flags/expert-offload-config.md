---
title: expert_offload_config
---

# `expert_offload_config`

> 单机 MoE 专家卸载：把部分专家权重放在 CPU 内存，按需把被选中的专家加载上卡，显存不足时可服务更大的 MoE。

| 属性 | 值 |
|---|---|
| 类型 | `dict` |
| 默认值 | `{}` |
| 状态 | ✅ active |
| 引入版本 | v0.34.0rc1 |
| 适用 | Ascend 950（A5）、MoE 模型、Model Runner V2 |

## 用法

```bash
vllm serve <moe-model> \
  --additional-config='{"expert_offload_config": {"enabled": true, "num_device_experts": 84}}'
```

## 子键

| 键 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `enabled` | bool | `false` | 启用专家权重卸载 |
| `num_device_experts` | int / null | `null` | 启用时必填。每层常驻专家槽数，需满足 `top_k <= num_device_experts < num_experts` |
| `protected_positions` | int / null | `null` | 受保护的验证位置数（含 anchor），范围 `1` 到 `num_speculative_tokens + 1` |
| `suffix_experts` | int / null | `null` | 每个受限验证行贡献的候选专家数，从 `0` 到路由器的 TopK |

## 机制

- 卸载路径要求 **Model Runner V2**、兼容的量化专家层、Ascend 950 硬件。
- 张量 / 数据 / 流水线 / 专家 / 上下文并行**均不支持**该卸载路径（须为 1）。
- `protected_positions` 与 `suffix_experts` **必须同时设置**才开启 DSpark 专家池路由；只设一个、在卸载关闭时设置、或在非 DSpark 上启用都会报错。

## 注意事项

- **专家池是有损优化**：限制专家选择会改变生成文本与模型精度，需自行评估是否可接受。
- 含 prefill 的批次整体走原生路由（卸载已为 prefill 加载全部专家）。
- draft 模型执行、profiling 与不兼容路由器回退到原生路由。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | — 不适用 |
| PD 分离 | — 不适用 |

单机专家卸载要求 TP/DP/PP/EP/CP 均为 1，PD 分离与同机混部形态都不适用（并行度不满足前置条件）。

[出处](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/configuration/additional_config.html)
<!-- DEPLOY_END -->

## 相关开关

- [`enable_fused_mc2`](enable-fused-mc2.md) — MC2 融合路径
- [`quantized_all_reduce_config`](quantized-all-reduce-config.md) — 量化 AllReduce
