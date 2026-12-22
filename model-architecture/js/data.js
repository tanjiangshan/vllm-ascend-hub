/* Model Architecture Atlas: data for model comparison, backend mapping, protocols. */
window.ARCH_DATA = {

  // Model comparison matrix data
  modelComparison: [
    {
      feature: "Attention 类型",
      llama: "MHA / GQA",
      qwen: "GQA + QKV bias",
      deepseek: "MLA (Multi-head Latent Attention)",
      glm: "GQA + 独特位置编码",
      kimi: "线性注意力 + 全注意力混合",
      minimax: "Lightning Attention + 全注意力混合"
    },
    {
      feature: "MLP 类型",
      llama: "SwiGLU (稠密)",
      qwen: "SwiGLU (稠密)",
      deepseek: "DeepSeekMoE (细粒度专家 + 共享专家)",
      glm: "SwiGLU (稠密) / MoE",
      kimi: "MoE (细粒度专家)",
      minimax: "MoE (稀疏)"
    },
    {
      feature: "归一化",
      llama: "RMSNorm",
      qwen: "RMSNorm",
      deepseek: "RMSNorm",
      glm: "RMSNorm",
      kimi: "RMSNorm",
      minimax: "RMSNorm (变体)"
    },
    {
      feature: "位置编码",
      llama: "RoPE",
      qwen: "RoPE (NTK/YaRN 扩展)",
      deepseek: "RoPE (YaRN)",
      glm: "RoPE (变体)",
      kimi: "RoPE + 线性注意力无位置",
      minimax: "RoPE (混合)"
    },
    {
      feature: "KV Cache",
      llama: "标准 MHA/GQA cache",
      qwen: "GQA cache",
      deepseek: "MLA 压缩 KV cache (低秩)",
      glm: "GQA cache",
      kimi: "混合 cache (线性 + 全注意力)",
      minimax: "混合 cache"
    },
    {
      feature: "特殊机制",
      llama: "—",
      qwen: "—",
      deepseek: "MTP (多 token 预测)、DSA (稀疏注意力)",
      glm: "KDA (知识蒸馏注意力)",
      kimi: "RecoverSSM、Paired SFA Cache",
      minimax: "MSA (多头稀疏注意力)"
    },
    {
      feature: "vllm 源码文件",
      llama: "llama.py",
      qwen: "qwen2.py / qwen3.py",
      deepseek: "deepseek_v2.py / deepseek_v3.py",
      glm: "glm4.py / glm4_moe.py",
      kimi: "kimi_k2.py",
      minimax: "minimax_text_01.py"
    },
    {
      feature: "vllm-ascend 适配",
      llama: "llama_eagle3.py (投机)",
      qwen: "qwen4_exp/ (目录化)",
      deepseek: "deepseek_v4/ + deepseek_v41/ (目录化)",
      glm: "glm5next/ (目录化)",
      kimi: "kimi_k3/ (目录化)",
      minimax: "minimax_m3/ (目录化)"
    }
  ],

  // Attention backend mapping (from vllm-ascend platform.py)
  backendMap: [
    { mla: true, sparse: false, compress: false, backend: "AscendMLABackend", path: "vllm_ascend.attention.mla_v1" },
    { mla: false, sparse: false, compress: false, backend: "AscendAttentionBackend", path: "vllm_ascend.attention.attention_v1" },
    { mla: true, sparse: true, compress: false, backend: "AscendSFABackend", path: "vllm_ascend.attention.sfa_v1" },
    { mla: true, sparse: false, compress: true, backend: "AscendDSABackend", path: "vllm_ascend.attention.dsa_v1" }
  ],

  // Protocol groups (28 protocols from interfaces.py)
  protocolGroups: [
    {
      name: "多模态",
      protocols: ["SupportsMultiModalEmbeddings", "SupportsMultiModal", "SupportsMultiModalPruning", "SupportsMRoPE"]
    },
    {
      name: "并行与分布式",
      protocols: ["SupportsPP", "SupportsHCSP", "SupportsEncoderCudaGraph"]
    },
    {
      name: "投机推理",
      protocols: ["SpeculativeDraftModel", "SupportsEagleBase", "SupportsEagle", "SupportsEagle3"]
    },
    {
      name: "MoE 与量化",
      protocols: ["MixtureOfExperts", "SupportsLoRA", "SupportsQuant"]
    },
    {
      name: "状态空间模型",
      protocols: ["HasInnerState", "IsAttentionFree", "IsHybrid", "SupportsMambaPrefixCaching", "SupportsReplaySSM"]
    },
    {
      name: "其他能力",
      protocols: ["SupportsScoreTemplate", "SupportsKVCacheGrouping", "HasNoOps", "SupportsCrossEncoding", "SupportsLateInteraction", "SupportsRealtime", "SupportsTranscription"]
    }
  ],

  // Linear family
  linearFamily: [
    {
      name: "ColumnParallelLinear",
      line: 436,
      split: "按输出维度列切",
      usage: "q_proj、k_proj、v_proj、gate_proj、up_proj",
      desc: "每个 rank 持有输出维度的 1/tp_size，计算后不需要通信"
    },
    {
      name: "MergedColumnParallelLinear",
      line: 686,
      split: "列切 + 多列合并",
      usage: "gate_up_proj（gate 和 up 合并为一个 Linear）",
      desc: "将 gate_proj 和 up_proj 合并为一次矩阵乘法，减少 kernel launch"
    },
    {
      name: "QKVParallelLinear",
      line: 1011,
      split: "列切 + Q/KV 非对称处理",
      usage: "qkv_proj（GQA/MQA 的 KV head 复制或切分）",
      desc: "Q head 和 KV head 数量不同时（GQA），自动处理 KV head 的复制或切分"
    },
    {
      name: "RowParallelLinear",
      line: 1653,
      split: "按输入维度行切 + all-reduce",
      usage: "o_proj、down_proj",
      desc: "每个 rank 持有输入维度的 1/tp_size，计算后需要 all-reduce 汇总"
    }
  ],

  // Adaptation methods
  adaptMethods: [
    {
      method: "继承",
      methodEn: "inherit",
      desc: "class AscendXxxForCausalLM(upstream.XxxForCausalLM)，只重写不兼容的方法",
      example: "AscendQwen4ExpForCausalLM 重写 get_mamba_specs_from_config",
      file: "qwen4_exp/model.py"
    },
    {
      method: "模块替换",
      methodEn: "replace",
      desc: "在 import 后替换 upstream 模块的类属性/函数（monkey-patch 模块级）",
      example: "upstream_model.Qwen4ExpModel = AscendQwen4ExpModel",
      file: "qwen4_exp/model.py:76"
    },
    {
      method: "算子替换",
      methodEn: "op",
      desc: "换掉 CUDA glue 函数 / CustomOp 实现",
      example: "upstream_hc.grouped_gemma_rmsnorm = grouped_gemma_rmsnorm",
      file: "qwen4_exp/model.py:42-46"
    },
    {
      method: "自定义 Attention",
      methodEn: "custom",
      desc: "新写 AttentionLayerBase 实现并挂进模型",
      example: "AscendQwen4ExpQSAAttention（DSAAttention 等）",
      file: "models/layer/attention/"
    }
  ],

  // vllm-ascend model registry
  modelRegistry: [
    { arch: "Qwen4ExpForCausalLM", impl: "qwen4_exp:AscendQwen4ExpForCausalLM" },
    { arch: "KimiLinearForCausalLM", impl: "kimi_k3.kimi_k3:AscendKimiLinearForCausalLM" },
    { arch: "DeepseekV4ForCausalLM", impl: "deepseek_v4.model:AscendDeepseekV4ForCausalLM" },
    { arch: "DeepseekV41ForCausalLM", impl: "deepseek_v41.vl_model:AscendDeepseekV41ForCausalLM" },
    { arch: "MiniMaxM3SparseForCausalLM", impl: "minimax_m3:MiniMaxM3SparseForCausalLM" },
    { arch: "Glm5NextForCausalLM", impl: "glm5next.model:Glm5NextForCausalLM" },
    { arch: "Step5ForCausalLM", impl: "step5.model:AscendStep5ForCausalLM" },
    { arch: "DeepSeekMTPModel", impl: "deepseek_mtp:AscendDeepSeekMTP" },
    { arch: "Qwen3DSparkModel", impl: "qwen3_dspark:AscendQwen3DSparkForCausalLM" },
    { arch: "DFlash2DraftModel", impl: "qwen3_dflash2:DFlash2Qwen3ForCausalLM" }
  ]
};
