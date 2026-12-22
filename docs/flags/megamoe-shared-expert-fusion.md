---
title: megamoe_shared_expert_fusion
---

# `megamoe_shared_expert_fusion`

> **内部派生字段，不可直接设置**：由 `enable_fused_mc2 == 3` 推导，表示 MegaMoe 把共享专家融合进算子。

| 属性 | 值 |
|---|---|
| 类型 | `bool` |
| 默认值 | `false` |
| 状态 | ✅ active（内部派生） |
| 引入版本 | v0.34.0rc1 |
| 适用芯片 | A5 / 950 |

## 机制

- 该值不是从 `additional-config` 读取的开关，而是在配置初始化时计算：
  `self.megamoe_shared_expert_fusion = self.enable_fused_mc2 == 3`。
- `enable_fused_mc2=2` 时为 `false`（共享专家保持独立）；`=3` 时为 `true`（融合进算子）。
- 源码注释明确标注 `Internal flag, not user-settable`。

## 注意事项

!!! warning "不要写入 additional-config"
    传入该键不会生效——它会在初始化时被 `enable_fused_mc2` 推导覆盖。
    要控制共享专家融合，请设置 [`enable_fused_mc2`](enable-fused-mc2.md) 为 `2` 或 `3`。

- 依赖 `cann_ops_transformer` 包；缺失时该派生值会被复位为 `false`。

<!-- DEPLOY_START -->
## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。「未见官方说明」≠ 不能开，仅表示官方文档未给出专门约束。

| 维度 | 结论 |
|---|---|
| 混部（colocated） | ◻️ 未见官方说明 |
| PD 分离 | ◻️ 未见官方说明 |

内部派生字段，部署形态由 enable_fused_mc2 决定，官方未给出单独约束。


<!-- DEPLOY_END -->

## 相关开关

- [`enable_fused_mc2`](enable-fused-mc2.md) — 真正控制本字段的上层开关
- [`enable_mlapo`](enable-mlapo.md) — MLA 预处理融合
