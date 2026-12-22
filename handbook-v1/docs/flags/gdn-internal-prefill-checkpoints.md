---
title: gdn_internal_prefill_checkpoints
---

# `gdn_internal_prefill_checkpoints`

> 启用 GDN 的内部 prefill 检查点复用（**实验性**），默认关闭等待数值与性能验证。

| 属性 | 值 |
|---|---|
| 类型 | `bool` |
| 默认值 | `false` |
| 状态 | ✅ active（Experimental） |
| 引入版本 | v0.34.0rc1 |
| 适用 | GDN 层，受支持 NPU |

## 用法

```bash
vllm serve <gdn-model> \
  --additional-config='{"gdn_internal_prefill_checkpoints": true}'
```

## 前置条件

- align 模式前缀缓存
- BF16
- `K=V=128`
- `PCP=1`
- 无 ubatching

## 注意事项

- **实验性**：默认关闭，等待受支持 NPU 上的数值与性能验证。
- **KV 传输配置存在时会回退**到既有 prefill 调度（调度器与 worker 无法安全假设相同的内部检查点边界）。
- 缺少 lookahead 哈希的旧 EAGLE / MTP 丢块同样回退。
- 上游的全层能力检查在某个循环层无法导出检查点时，会保留 split prefill。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ◻️ 未见官方说明 |

KV 传输配置存在时会回退到既有 prefill 调度，故 PD 分离场景下该优化不一定生效；官方未给出混部专门说明。


<!-- DEPLOY_END -->

## 相关开关

- [`enable_kvpp`](enable-kvpp.md) — KV 按层并行
- [`enable_pcp_o_proj_weight_sharding`](enable-pcp-o-proj-weight-sharding.md) — PCP 权重分片
