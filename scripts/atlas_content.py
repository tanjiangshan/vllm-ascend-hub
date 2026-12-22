"""Authored learning content for the feature-flag atlas.

This file contains explanatory prose only. Flag defaults, versions and engine
arguments always come from data/*.yaml; never duplicate those values here.
"""

VERSIONS = ["v0.23.0", "v0.30.0", "v0.32.0rc1", "v0.34.0rc1", "main"]

TOPICS = [
    {
        "slug": "moe-communication", "number": "01", "anchor": "t-moe",
        "title": "MoE 通信与计算重叠", "title_en": "MoE communication & overlap",
        "problem": "EP 越大，dispatch / combine 越容易盖过专家计算。先分清融合、重叠和通信量化，再决定开哪个。",
        "problem_en": "As EP grows, dispatch/combine can dominate expert compute. Separate fusion, overlap and communication quantization before choosing a flag.",
        "keys": ["enable_fused_mc2", "mc2_comm_alg", "combine_quant_mode", "enable_shared_expert_dp", "multistream_overlap_shared_expert", "multistream_dsv4_dsa_overlap", "multistream_engram_overlap", "enable_flashcomm1", "enable_prefill_mc2", "mix_placement", "mega_moe_max_tokens", "quantized_all_reduce_config", "expert_offload_config", "megamoe_shared_expert_fusion", "enable_flashcomm2_parallel_size", "enable_matmul_allreduce", "enable_mc2_hierarchy_comm", "multistream_overlap_gate"],
        "diagram": "moe", "demo": "moe",
        "decision": [
            ("先确认模型与 EP 拓扑", "这些开关只服务于 MoE；GQA 稠密模型不会因为开启它们而获得 MoE 收益。"),
            ("通信与计算串行？", "优先评估 enable_fused_mc2；容量上限同时看 mega_moe_max_tokens。"),
            ("跨机带宽是瓶颈？", "按芯片选择 mc2_comm_alg，再评估 combine_quant_mode 或 quantized_all_reduce_config；量化是有损路径。"),
            ("共享专家与通信无法重叠？", "检查 multistream_overlap_shared_expert 与 enable_shared_expert_dp 的组合和显存成本。"),
        ],
        "acceptance": "固定 EP/TP、模型和请求负载，比较融合前后 TPOT、输出吞吐、显存与精度。跨机场景还要记录集合通信耗时；不能只看单次 forward。",
    },
    {
        "slug": "scheduling-eplb", "number": "02", "anchor": "t-scheduling",
        "title": "负载均衡与调度", "title_en": "Load balancing & scheduling",
        "problem": "热点专家排队、冷点专家闲置，和 PD 节点角色，是两类不同问题。先判断瓶颈在专家权重还是请求调度。",
        "problem_en": "Hot experts and P/D node roles are different problems. Identify whether the bottleneck is expert placement or request scheduling.",
        "keys": ["eplb_config", "enable_force_eplb", "force_eplb_peak_to_mean", "scheduler_config", "recompute_scheduler_enable", "dyntra_lb_config", "enable_balance_scheduling", "short_request_first_config", "batch_job_sched_config", "dynamic_eplb", "profiling_chunk_config"],
        "diagram": "eplb", "demo": "eplb",
        "decision": [
            ("专家负载长期倾斜？", "从 eplb_config 的负载采集与放置模式入手；不要把性能分析用的 enable_force_eplb 当成生产均衡方案。"),
            ("PD 分离 D 节点 KV 压力大？", "评估 recompute_scheduler_enable；P 节点或混部不要照搬。"),
            ("长短 prefill 相互阻塞？", "比较 short_request_first_config 与 batch_job_sched_config，注意二者不能随意叠加。"),
            ("只想测性能上限？", "enable_force_eplb 与 force_eplb_peak_to_mean 会替换真实路由，输出不可用于精度评估。"),
        ],
        "acceptance": "同时记录 rank 级专家负载、有效 batch、排队时间、TPOT 和系统吞吐。负载更均匀但吞吐下降时，检查重排与同步成本。",
    },
    {
        "slug": "kv-memory-format", "number": "03", "anchor": "t-kvfmt",
        "title": "KV Cache 量化与内存格式", "title_en": "KV cache quantization & memory formats",
        "problem": "布局、量化和卸载都省显存，但精度与算子约束不同。先确定你要省的是权重、KV，还是激活。",
        "problem_en": "Layout, quantization and offload all save memory, with different precision and operator constraints. Identify whether weights, KV or activations are the target.",
        "keys": ["weight_nz_mode", "enable_kv_nz", "enable_transpose_kv_cache_by_block", "sparse_kv_offload_config", "enable_sparse_li_c8", "enable_sparse_sfa_c8", "c8_enable_reshape_optim", "hamming_sparse", "sfa_dcp_force_tmajor_restore", "fp8_mode", "kv_pool_get_merge_layers"],
        "diagram": "memory", "demo": None,
        "decision": [
            ("权重布局不匹配？", "按权重格式选择 weight_nz_mode；RL 路径可能强制覆盖该值。"),
            ("MLA KV 占用过高？", "评估 enable_kv_nz 与量化入口；不要把已派生的 sparse C8 键当成独立开关。"),
            ("稀疏 KV 需要下沉 DRAM？", "只在支持的 D 节点配置 sparse_kv_offload_config，并检查显存/内存两侧容量。"),
            ("FP8 checkpoint 如何执行？", "fp8_mode 在 mxfp8 与 native 间选择；native 的块尺寸、硬件和 EPLB 约束必须同时满足。"),
        ],
        "acceptance": "记录 KV 块数、可用显存、最大并发与精度。任何量化或稀疏路径都要保留未量化基线，不能把可启动当成无损。",
    },
    {
        "slug": "graphs-compilation", "number": "04", "anchor": "t-graph",
        "title": "图与编译", "title_en": "Graphs & compilation",
        "problem": "图重放减少 launch 与 CPU 调度开销，但 capture 形状、模型和前后端都有约束。vLLM 与 Ascend 两层配置必须一起读。",
        "problem_en": "Graph replay reduces launch and CPU overhead, but capture shapes, models and backends impose constraints. Read the vLLM and Ascend layers together.",
        "keys": ["ascend_compilation_config", "xlite_graph_config", "ascend_fusion_config", "ascend_warmup_config", "pa_shape_list"],
        "diagram": "graph", "demo": "graph",
        "decision": [
            ("先确定执行基线", "用 eager 验证模型与配置正确，再引入 PIECEWISE / FULL；不要在错误配置上直接调图。"),
            ("decode launch 开销明显？", "评估 ascend_compilation_config；capture size 必须覆盖实际 batch 与投机验证形状。"),
            ("模型走 Xlite？", "按 xlite_graph_config 的模型范围与 full_mode 语义选择，不把 full_mode 理解成所有场景都更快。"),
            ("启动时间过长？", "ascend_warmup_config 只把部分预热与权重加载重叠，不减少总计算量。"),
        ],
        "acceptance": "分别记录启动时间、首步与稳态时延、图命中/回退日志和显存。图模式 faster 的结论必须来自稳态，而不是包含 capture 的首轮。",
    },
    {
        "slug": "pd-parallelism", "number": "05", "anchor": "t-pd",
        "title": "PD 分离与并行", "title_en": "P/D disaggregation & parallelism",
        "problem": "P 与 D 的资源瓶颈不同，同一个键不能机械地双端照抄。先标节点角色，再选并行与权重分片。",
        "problem_en": "P and D have different bottlenecks. Label node roles before choosing parallelism and weight sharding; do not copy one config to both sides.",
        "keys": ["enable_pcp_embedding_lmhead_weight_sharding", "enable_pcp_o_proj_weight_sharding", "finegrained_tp_config", "enable_mlapo", "mlapo_keep_prefill_weights", "enable_cpu_binding", "enable_context_parallel", "enable_dsa_cp", "enable_shared_expert_dp"],
        "diagram": "pd", "demo": "pd",
        "decision": [
            ("PCP > 1？", "检查 embedding/LMHead 与 O-projection 分片是否被其他采样或细粒度 TP 配置禁用。"),
            ("D 节点需要更细并行粒度？", "评估 finegrained_tp_config，并同时检查重算调度与卸载路径。"),
            ("D 节点本地 prefill 崩溃？", "mlapo_keep_prefill_weights 用显存换稳定；它不是通用的性能开关。"),
            ("还在使用旧 CP 键？", "enable_context_parallel / enable_dsa_cp 已退出主线，按版本矩阵迁移到当前 PCP 路径。"),
        ],
        "acceptance": "P、D 分别验收，记录角色、TTFT、TPOT、KV 传输、显存和本地 prefill 回退。双端总吞吐提升不能掩盖其中一端持续报错。",
    },
    {
        "slug": "kv-reuse-pooling", "number": "06", "anchor": "t-kvp",
        "title": "KV 复用与池化", "title_en": "KV reuse & pooling",
        "problem": "KVPP 在 TP/PCP 域内分摊冗余 KV；KV 池化跨实例复用 KV。前者是 additional-config，后者入口在 kv-transfer-config。",
        "problem_en": "KVPP shards redundant KV inside a TP/PCP domain; KV pooling reuses KV across instances. Their configuration entry points differ.",
        "keys": ["enable_kvpp", "kv_pool_range_debug", "shared_engram", "multistream_engram_overlap", "gdn_internal_prefill_checkpoints"],
        "diagram": "kvpp", "demo": "kvpp",
        "decision": [
            ("同组 TP rank 存了重复 MLA/SFA KV？", "评估 enable_kvpp；分组大小是 TP × PCP，不是整个 DP 或 PP 域。"),
            ("需要跨 P/D 实例共享 Engram 表？", "使用 shared_engram，并满足 cpu_offload、shutdown timeout 与 PP=1 等前置。"),
            ("要定位池化传输问题？", "kv_pool_range_debug 只用于短期审计，正常运行保持关闭。"),
            ("GDN prefill 想复用内部检查点？", "该路径仍是实验性；KV 传输等配置会回退到既有调度。"),
        ],
        "acceptance": "检查每层 KV 所有权、可用 KV 块数、上下文容量和传输日志。KVPP 的容量倍数不是吞吐倍数，必须另测性能。",
    },
    {
        "slug": "speculative-decoding", "number": "07", "anchor": "t-spec",
        "title": "投机解码", "title_en": "Speculative decoding",
        "problem": "手册负责配置边界；算法结构、接受长度与收益归因请配合投机推理图鉴阅读。旧动态投机键已在 v0.34.0rc1 退出。",
        "problem_en": "This handbook covers configuration boundaries; use the speculative-decoding atlas for algorithms and acceptance economics. Legacy dynamic-spec keys were removed in v0.34.0rc1.",
        "keys": ["dynamic_spec_config", "draft_window_size", "rejection_sampler_config", "gdn_internal_prefill_checkpoints"],
        "diagram": "spec", "demo": None,
        "decision": [
            ("先确认版本", "dynamic_spec_config 与 draft_window_size 只用于理解 v0.32.0rc1 及更早配置；新部署不要照搬。"),
            ("需要理解 draft / verify？", "进入站内投机推理图鉴，按方法、K、图档位和负载边界学习。"),
            ("要调整接受阈值？", "rejection_sampler_config 的 entropy verify 可能改变接受语义，必须加质量门。"),
        ],
        "acceptance": "同时记录 AL、TPOT、mean/P99 ITL、E2EL、输出吞吐和质量。AL 上升不代表更快，TPOT 下降也不代表系统吞吐提高。",
    },
    {
        "slug": "runtime-guard", "number": "08", "anchor": "t-guard",
        "title": "稳定性与监控", "title_en": "Runtime guard & observability",
        "problem": "Runtime Guard 负责发现异常和保留现场，不负责让模型更快。按“先报告、再转储、最后热更新”的顺序开启。",
        "problem_en": "Runtime Guard detects anomalies and preserves evidence; it does not make inference faster. Enable reports, then dumps, then hot reload.",
        "keys": ["runtime_config", "runtime_config_path", "runtime_config_hot_reload", "runtime_report_dir", "runtime_dump_dir", "dump_config", "dump_config_path", "msmonitor_use_daemon", "ascend_log_path", "npu_op_timeout_seconds", "torch_npu_profiler_with_stack"],
        "diagram": "guard", "demo": None,
        "decision": [
            ("线上出现异常但缺少证据？", "先配置报告路径与检测器，确认报告可读后再开 KV dump。"),
            ("需要不重启调整检测器？", "使用 runtime_config_hot_reload；启动叠加层与 JSON 热更新的生效范围不同。"),
            ("算子疑似卡死？", "npu_op_timeout_seconds 只在 fault tolerance 下生效；profiler 调用栈则另有时延开销。"),
        ],
        "acceptance": "用可控异常验证报告、dump 配额和磁盘权限。监控本身也要测量开销，生产环境不要长期保留逐层调试日志。",
    },
    {
        "slug": "training-rl", "number": "09", "anchor": "t-rl",
        "title": "训练与 RL", "title_en": "Training & RL",
        "problem": "RL rollout 需要权重同步、配置重置和采样证据，不是把 serving 最优配置原样搬进训练循环。",
        "problem_en": "RL rollout needs weight synchronization, config resets and sampling evidence; do not copy a serving-optimal config into the training loop.",
        "keys": ["rl_config", "refresh", "rejection_sampler_config", "enable_cpu_binding", "weight_nz_mode", "weight_prefetch_config"],
        "diagram": "rl", "demo": None,
        "decision": [
            ("接入 RL 框架？", "先读 rl_config 的总开关与强制覆盖项，确认它不会与你手动设置的优化键冲突。"),
            ("每轮训练都要重置配置？", "refresh 用于 RLHF/测试循环，不是常规 serving 的热更新按钮。"),
            ("要做训练—推理一致性？", "分别检查 batch invariant、采样 mask 与 rejection sampler，不把 entropy verify 当成无损过滤。"),
        ],
        "acceptance": "固定 rollout 数据与权重版本，检查样本分布、接受率、输出质量和权重同步结果；性能验收放在语义验收之后。",
    },
]

GUIDES = [
    ("config-entry-points", "配置入口", "Configuration entry points", "config-entry-points.md"),
    ("quick-start", "快速上手", "Quick start", "quick-start.md"),
    ("version-selection", "版本选择", "Choose a version", None),
    ("acceptance", "验收与排障", "Acceptance & troubleshooting", None),
    ("migration", "环境变量迁移", "Environment-variable migration", "migration.md"),
    ("version-history", "版本历史", "Version history", "version-history.md"),
    ("contributing", "贡献指南", "Contributing", "contributing.md"),
]

CATEGORY_LABELS = {
    "parallel": ("并行策略", "Parallelism"),
    "cache": ("KV 缓存与内存", "KV cache & memory"),
    "scheduling": ("调度与内存", "Scheduling & memory"),
    "compilation": ("编译与图", "Compilation & graphs"),
    "model": ("模型与加载", "Model & loading"),
    "speculative": ("投机解码", "Speculative decoding"),
    "kvtransfer": ("KV 传输与 PD 分离", "KV transfer & P/D"),
    "multimodal": ("多模态", "Multimodal"),
    "serving": ("服务端", "Serving"),
    "rl": ("RL 训练", "RL training"),
}
