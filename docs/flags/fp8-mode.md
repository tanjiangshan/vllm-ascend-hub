---
title: fp8_mode
---

# `fp8_mode`

> 决定块状 FP8 权重（`quant_method: "fp8"`）如何执行：重化成 MXFP8，还是保留原生 float8 权重直接做块状 matmul。

| 属性 | 值 |
|---|---|
| 类型 | `str` |
| 默认值 | `"mxfp8"` |
| 状态 | ✅ active |
| 引入版本 | v0.34.0rc1 |
| 适用芯片 | A5 / 950（块状 FP8 权重） |

## 用法

```bash
vllm serve <fp8-blockwise-model> \
  --additional-config='{"fp8_mode": "native"}'
```

## 取值

| 取值 | 行为 |
|---|---|
| `mxfp8`（默认） | 把权重重新量化为 MXFP8，每 32 元素一个 E8M0 缩放 |
| `native` | 保留 checkpoint 的 float8 权重与 128×128 块缩放，直接走块状 FP8 matmul |

## 注意事项

- **`native` 的三项硬前置**：128×128 权重块、**关闭动态 EPLB**、Ascend 950（A5）硬件；任一不满足启动即报错，而不是静默降级。
- 块状 FP8 权重只在 950 上可执行；其他硬件应改用 BF16 版本或重新量化。
- `mxfp8` 目前更快，故为默认；官方说明该选项与 MXFP8 实现都会在 native 路径优化后弃用。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ◻️ 未见官方说明 |

未见官方文档对本开关在混部（colocated）或 PD 分离部署下的专门说明；它跟随权重格式与硬件，实践上可按全节点统一配置处理，欢迎补充实测结论。


<!-- DEPLOY_END -->

## 相关开关

- [`quantized_all_reduce_config`](quantized-all-reduce-config.md) — 量化 AllReduce
- [`enable_force_eplb`](enable-force-eplb.md) — 动态 EPLB（native 需关闭）
