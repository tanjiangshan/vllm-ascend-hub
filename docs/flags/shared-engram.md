---
title: shared_engram
---

# `shared_engram`

> 把 Engram 主机表在多个 P/D 引擎实例间共享，避免每个实例各存一份完整表。

| 属性 | 值 |
|---|---|
| 类型 | `dict` |
| 默认值 | `null` |
| 状态 | ✅ active |
| 引入版本 | v0.34.0rc1 |
| 适用芯片 | A2 / A3 / A5 |

## 用法

```bash
vllm serve <model> \
  --shutdown-timeout 120 \
  --additional-config='{"shared_engram": {"store_url": "tcp://10.0.0.1:8001", "world_size": 16, "contribute": true, "timeout_seconds": 1800}}'
```

## 子键

| 键 | 类型 | 默认 | 说明 |
|---|---|---|---|
| `store_url` | str | 必填 | `tcp://host:port`，所有 worker 需可达同一 ConfigStore 端口（1–65535） |
| `world_size` | int | 必填 | 池内**模型 worker 总数**（跨所有引擎），不是引擎数，也不是最大容量 |
| `contribute` | bool | 必填 | `true` 表示本引擎 worker 分配并加载等分表分片；`false` 为零容量读者。至少一个 worker 必须贡献 |
| `timeout_seconds` | int | `1800` | MemFabric 成员与加载同步超时 |

## 机制

- 表分片经 RDMA / ConfigStore 汇聚，各实例只保存自己那份分片，而不是各自一份全量表。
- `backend` 取 `a2` / `a3` / `a5`，按硬件选择 Host VMM 或 RDMA 路径。

## 注意事项

- **必须已启用 Engram `cpu_offload`**，否则启动报错。
- **`--shutdown-timeout` 必须 > 0**，用于回收 reader 租约。
- **`pipeline-parallel-size` 必须为 1**。
- **不支持 sleep mode 与 dummy 加载**。
- **同一时间只能配置一个共享池**：`embedded_pool` / `standalone_pool` / `shared_engram` 三选一，同时设置会报 `Configure only one shared pool`。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ✅ 双端 |

该键的设计目标就是跨 P/D 引擎实例共享 Engram 主机表（RDMA/ConfigStore 汇聚），因此 P、D 两侧都可配置；同机混部未见官方专门说明。

[出处](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/shared_engram.html)
<!-- DEPLOY_END -->

## 相关开关

- [`multistream_engram_overlap`](multistream-engram-overlap.md) — Engram 多流重叠
- [`sparse_kv_offload_config`](sparse-kv-offload-config.md) — 稀疏 KV 卸载
