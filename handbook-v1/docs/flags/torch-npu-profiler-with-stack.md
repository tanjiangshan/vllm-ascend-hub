---
title: torch_npu_profiler_with_stack
---

# `torch_npu_profiler_with_stack`

> 当 `--profiler-config` 的 `torch_profiler_with_stack` 为 `true` 时，默认采集算子级调用栈。

| 属性 | 值 |
|---|---|
| 类型 | `bool` |
| 默认值 | `false` |
| 状态 | ✅ active |
| 引入版本 | main（v0.34.0rc1 尚无） |
| 前置 | `--profiler-config` 中 `torch_profiler_with_stack=true` |

## 用法

```bash
vllm serve <model> \
  --profiler-config '{"profiler": "torch", "torch_profiler_with_stack": true}' \
  --additional-config='{"torch_npu_profiler_with_stack": true}'
```

## 机制

- 开启后，profiler 输出会附带算子级调用栈，便于定位热点来源。
- 单次会话可在 `/start_profile` 请求里用 `profiler_kwargs.with_stack` 覆盖本项。

## 注意事项

- **采集调用栈有额外时间开销**，故默认关闭；只在需要定位调用路径时临时开启。
- 仅当 `--profiler-config` 的 `torch_profiler_with_stack` 已为 `true` 时才起作用。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ◻️ 未见官方说明 |

纯 profiler 行为开关，未见官方对混部或 PD 分离的专门说明；按需在需要采集调用栈的节点开启即可。


<!-- DEPLOY_END -->

## 相关开关

- [`msmonitor_use_daemon`](msmonitor-use-daemon.md) — msmonitor 守护模式
- [`npu_op_timeout_seconds`](npu-op-timeout-seconds.md) — NPU 算子超时
