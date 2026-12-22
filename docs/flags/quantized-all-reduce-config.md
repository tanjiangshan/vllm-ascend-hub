---
title: quantized_all_reduce_config
---

# `quantized_all_reduce_config`

> 对大 BF16 集合通信启用**有损**量化 AllReduce，换取通信带宽下降。

| 属性 | 值 |
|---|---|
| 类型 | `dict` |
| 默认值 | `{}` |
| 状态 | ✅ active |
| 引入版本 | v0.34.0rc1 |
| 适用芯片 | A2（INT8）、A5 / 950DT（INT8 + MXFP8）；A3 不支持 |

## 用法

```bash
vllm serve <model> \
  --additional-config='{"quantized_all_reduce_config": {"enable": true, "min_numel": 16777216}}'
```

## 子键

| 键 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `enable` | bool | `false` | 开启量化 AllReduce |
| `quant_dtype` | str | A2 `int8`；950DT `mxfp8` | `int8` 或 `mxfp8`；`mxfp8` 仅 A5 可用 |
| `min_numel` | int | `16777216` | 量化门槛，按每 rank **原始完整 BF16 张量**元素数计；要求 `numel >= min_numel` |

## 机制

- 仅对**大 BF16 输入**生效，小张量仍走原始通信。
- 推荐起点 `16777216`（32 MiB BF16）；若量化通信反而变慢，可上调到 `41943040`（80 MiB）或 `83886080`（160 MiB）再比较。
- 与 FlashComm1 / 序列并行**源码互斥**：两者同时启用时本项会被自动关闭并告警。

## 注意事项

!!! danger "有损，可能降低精度"
    量化通信不是无损加速。若精度退化不可接受，需在每个 worker 上显式设置
    `quantized_all_reduce_config.enable=false`，或从 `--additional-config` 中整体省略该键。

- **所有 worker 必须使用同一份配置**。
- A3 不支持该特性。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ◻️ 未见官方说明 |

未见官方文档对本开关在混部（colocated）或 PD 分离部署下的专门说明；要求所有 worker 配置一致，实践上可按全节点统一配置处理，欢迎补充实测结论。


<!-- DEPLOY_END -->

## 相关开关

- [`enable_flashcomm1`](enable-flashcomm1.md) — 与之互斥的序列并行开关
- [`expert_offload_config`](expert-offload-config.md) — 单机专家卸载
