---
title: 环境变量
---

# 环境变量

上游自 PR #9064 起的迁移**已完成**：旧环境变量已从运行时移除、不再生效，配置一律走 `--additional-config`（见[迁移对照表](migration.md)）。下表只剩仍以环境变量形态存在的入口。

## 运行时环境变量

| 环境变量 | 类型 | 默认值 | 说明 |
|---|---|---|---|
| `VLLM_ASCEND_ENABLE_BATCH_MEMCPY` | `"1"` / `"0"` / 未设置 | 未设置（自动） | 控制 KV cache 卸载的 `aclrtMemcpyBatchAsync` 编译路径。`"1"` 强制启用，`"0"` 强制禁用，未设置则按 CANN 头文件自动检测。**注意**：没有对应的 `--additional-config` 键，只能用环境变量。 |
| `HCCL_SO_PATH` | 路径 | 未设置（`libhccl.so`） | pyhccl 通信后端使用的 HCCL 库路径。仅在使用 pyhccl 后端时需要显式指定 |

!!! warning "已在 v0.34.0rc1 移除"
    `DYNAMIC_EPLB` 与 `EXPERT_MAP_RECORD` 在 v0.34.0rc1 起已从源码中删除，设置不再有任何效果。
    - `DYNAMIC_EPLB`：原为动态 EPLB 的安全防护；其对应开关 [`dynamic_eplb`](flags/dynamic-eplb.md) 也已移除。
    - `EXPERT_MAP_RECORD`：原为 EPLB 录制模式开关；录制相关配置改用 `eplb_config`。

## 部署形态

> 混部 = PD 共置（colocated）或同机多实例共享 NPU；PD 分离 = P/D 节点经 KV 传输分离部署。剩余两个运行时环境变量均**未见官方文档给出部署形态限制**，按节点统一设置即可；「未见官方说明」≠ 不能开。

| 环境变量 | 混部（colocated） | PD 分离 |
|---|---|---|
| `VLLM_ASCEND_ENABLE_BATCH_MEMCPY` | ◻️ 未见官方说明 | ◻️ 未见官方说明 |
| `HCCL_SO_PATH` | ◻️ 未见官方说明 | ◻️ 未见官方说明 |

如需逐开关的部署形态结论（含官方出处），见各[特性开关详情页](flags/index.md)的「部署形态」节。

## 构建期环境变量

以下变量影响**源码编译**，不影响运行时行为，完整列表见[官方构建文档](https://docs.vllm.ai/projects/ascend/en/latest/getting_started/installation.html)：

| 环境变量 | 默认值 | 说明 |
|---|---|---|
| `COMPILE_CUSTOM_KERNELS` | `1` | 是否编译自定义算子。无 NPU 环境跑单测时置 `0` |
| `MAX_JOBS` | CPU 核数 | 编译并行度 |
| `SOC_VERSION` | 自动检测 | 芯片版本，构建期通过 `npu-smi` 自动查询 |
| `ASCEND_HOME_PATH` | `/usr/local/Ascend/ascend-toolkit/latest` | CANN 工具包路径 |
| `VERBOSE` | `"0"` | 编译期详细日志开关，置 `1` 输出更多编译日志 |
| `CMAKE_BUILD_TYPE` | `Release` | CMake 构建类型：`Release` / `Debug` / `RelWithDebugInfo` |
| `C_COMPILER` | 系统默认 | C 编译器路径（源码编译自定义算子时指定） |
| `CXX_COMPILER` | 系统默认 | C++ 编译器路径（同上） |
| `VLLM_VERSION` | 未设置 | 源码安装 vLLM 时的版本覆写：本地源码装的 vLLM 版本号常与 PyPI 不一致，设此变量确保 vllm-ascend 依赖解析到正确版本（开发者场景） |

## 使用建议

- **部署配置优先用 `--additional-config`**：除上表"运行时环境变量"外，新配置一律走配置键，见[快速上手](quick-start.md)。
- **不要混用两种形式**：同一个开关同时以环境变量和配置键设置时，行为以源码实现为准（通常是配置键优先），混用会增加排查成本。
