---
title: 快速上手
---

# 快速上手：`--additional-config`

vLLM-Ascend 的特性开关通过 vLLM 的 `--additional-config` 参数传入，值为一个 JSON 对象。

!!! warning "环境变量迁移已完成"
    PR #9064 的环境变量迁移已完成，旧环境变量已从运行时移除、不再生效。新部署请使用 `--additional-config`；极少数只有环境变量形态的配置见[环境变量](env-vars.md)。详见[迁移对照表](migration.md)。

## 在线服务（`vllm serve`）

```bash
vllm serve deepseek-ai/DeepSeek-V3 \
  --additional-config='{"enable_fused_mc2": 1, "enable_kvpp": true}'
```

> 这组开关面向 MLA/MoE 模型，不要直接照搬到稠密 GQA 模型。通用布尔/布局开关的语法相同，但适用模型与默认值必须查对应详情页。

## 离线推理（Python API）

```python
from vllm import LLM

llm = LLM(
    model="deepseek-ai/DeepSeek-V3",
    additional_config={
        "enable_fused_mc2": 1,
        "enable_kvpp": True,
    },
)
```

## 嵌套配置

部分开关是对象（dict）类型，例如调度器与 EPLB 配置：

```bash
vllm serve Qwen/Qwen3-8B \
  --additional-config='{
    "scheduler_config": {"enable_balance_scheduling": true},
    "eplb_config": {"dynamic_eplb": true}
  }'
```

!!! note "旧版动态 EPLB"
    `eplb_config.dynamic_eplb` 与 `DYNAMIC_EPLB` 均已在 v0.34.0rc1 移除，下面嵌套示例仅用于理解 v0.32.0rc1 及更早配置。当前版本请先查[版本支持矩阵](version-matrix.md)，不要照搬旧动态 EPLB 配置。

## 常用引擎参数：录图模式

手册主角是 `--additional-config`，但部署时最常一起配的还有 vLLM 引擎参数 `--compilation-config` 的录图模式。PD 分离的 D 节点典型配方：

```bash
vllm serve <model> \
  --compilation-config '{"cudagraph_mode":"FULL_DECODE_ONLY"}'
```

- 语义：仅 decode batch 录整图，prefill / 混合批不录——D 节点保 TPOT；官方 PD 教程的主流配方。
- 不传时上游默认 `FULL_AND_PIECEWISE`：decode 录整图，prefill 与混合批走 PIECEWISE 分段图。
- 深入：[`--compilation-config` 详情页](engine-args/compilation-config.md)（取值、默认值推导、自动捕获尺寸、官方配方索引）。

## 常见错误

| 错误 | 原因 | 修正 |
|---|---|---|
| `must be either '0' or '1'` | 布尔开关传了 `"true"`/`"1"` 以外的字符串 | 布尔开关在 JSON 中用 `true`/`false` |
| 配置未生效 | 键名拼错或层级错误 | 对照[总览表](flags/index.md)检查键名与嵌套层级 |
| 启动报配置冲突 | 同时设置了互斥开关（如 `enable_force_eplb` 与 `eplb_config.dynamic_eplb`） | 查看详情页的 `conflicts` 字段 |
| MRv2 下 `enable_flashcomm1` 报错 | FlashComm1 仅支持 Model Runner V1 | MRv2 请改用 PCP，见对应版本说明 |

## 下一步

- [特性开关总览](flags/index.md)：全量速查表
- [引擎参数总览](engine-args/index.md)：vLLM 顶层引擎参数（含 `--compilation-config`）
- [迁移对照表](migration.md)：环境变量 → 配置键对照
- [环境变量](env-vars.md)：仍生效的独立环境变量
