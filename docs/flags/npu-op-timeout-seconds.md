---
title: npu_op_timeout_seconds
---

# `npu_op_timeout_seconds`

> NPU 算子执行超时（秒），并派生 HCCL 的 `HCCL_EXEC_TIMEOUT` 与 `HCCL_EVENT_TIMEOUT`。

| 属性 | 值 |
|---|---|
| 类型 | `int` |
| 默认值 | `60` |
| 状态 | ✅ active |
| 引入版本 | main（v0.34.0rc1 尚无） |
| 前置 | `--enable-fault-tolerance` |

## 用法

```bash
vllm serve <model> \
  --enable-fault-tolerance \
  --additional-config='{"npu_op_timeout_seconds": 120}'
```

## 机制

- 取值必须 ≥ 1。
- 派生 `HCCL_EXEC_TIMEOUT=T` 与 `HCCL_EVENT_TIMEOUT=T+1`（事件超时比执行超时多 1 秒）。
- **仅在开启 `--enable-fault-tolerance` 时生效**。

## 注意事项

- 未开故障容错时该键不产生运行时效果。
- 调大超时可减少慢算子误判超时，但会延长故障发现时间。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ◻️ 未见官方说明 |

未见官方文档对本开关在混部（colocated）或 PD 分离部署下的专门说明；实践上可按全节点统一配置处理，欢迎补充实测结论。


<!-- DEPLOY_END -->

## 相关开关

- [`msmonitor_use_daemon`](msmonitor-use-daemon.md) — msmonitor 守护模式
- [`runtime_config`](runtime-config.md) — Runtime Guard 配置
