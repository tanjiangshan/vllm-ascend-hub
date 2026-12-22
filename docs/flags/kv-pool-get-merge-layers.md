---
title: kv_pool_get_merge_layers
---

# `kv_pool_get_merge_layers`

> AscendStore 分层 KV 池按层预取时，一次合并的层数上限。

| 属性 | 值 |
|---|---|
| 类型 | `int` |
| 默认值 | `1` |
| 状态 | ✅ active |
| 引入版本 | main（v0.34.0rc1 尚无） |
| 适用 | 使用 AscendStore 分层 KV 池（layerwise） |

## 用法

```bash
vllm serve <model> \
  --additional-config='{"kv_pool_get_merge_layers": 2}'
```

## 机制

- 取值必须 ≥ 1（源码 `Field(default=1, ge=1, strict=True)`）。
- 实际生效值为 `min(该值, num_prefetch_layers)`，即不会超过单次预取涉及的层数。

## 注意事项

!!! warning "官方文档尚未收录"
    该键未出现在官方 `additional_config` 文档中，本页依据源码
    `vllm_ascend/ascend_config.py` 与 `pool_worker.py` 的用法整理。
    上游仍可能调整语义，升级前请以源码为准。

- 仅在 AscendStore 分层 KV 池路径上生效；未使用该池时该键无作用。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ◻️ 未见官方说明 |

该键作用于 AscendStore 分层 KV 池的按层预取路径；官方文档未给出混部或 PD 分离下的专门约束，实践上按使用该 KV 池的节点统一配置。


<!-- DEPLOY_END -->

## 相关开关

- [`enable_kvpp`](enable-kvpp.md) — KV 按层并行
- [`kv_pool_range_debug`](kv-pool-range-debug.md) — KV pool 审计日志
- [`sparse_kv_offload_config`](sparse-kv-offload-config.md) — 稀疏 KV 卸载
