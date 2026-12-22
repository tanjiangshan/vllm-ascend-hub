---
title: Engine args overview
---

# vLLM Engine Args Overview (Ascend context)

> Tables on this page are auto-generated from `data/engine-args.yaml` by `scripts/generate_tables.py`. Do not edit the table region by hand.
>
> **Inclusion rule**: only args that actually appear in vLLM-Ascend official docs (model tutorials, feature guides, quick_start, FAQs). Every arg exists in the vLLM source CLI definitions. **111 args**, grouped into 9 categories.
>
> Args here are top-level `vllm serve` command-line args (`--xxx`), defined by upstream vLLM and cross-platform; **Ascend-plugin-specific config keys** (`AscendConfig` fields passed via the `--additional-config` JSON) live in the [feature flags overview](../flags/index.md).
>
> 📍 Ascend configuration has **6 entry points** in total — this page is just one of them. Start from the [configuration entry points overview](../config-entry-points.md) (covers CLI value-domain patches, env vars, runtime_config.json and other entries not listed here).

## Relationship to official docs

- vLLM's official args docs cover 270+ args; this table focuses on the **Ascend deployment context** (real usage in official tutorials, recommended values, Ascend notes).
- Each arg's "Official docs" column links to the specific tutorial page it was taken from — click through to see the original command line.
- Defaults come from the vLLM source dataclass definitions (`ParallelConfig`/`ModelConfig`/`VllmConfig`), not prose.
- Key args have dedicated detail pages (linked arg names).

<!-- EA_TABLE_START -->
### Parallelism

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| `--api-server-count` | `str` | `None` | Number of API server processes. Improves request ingress throughput under high concurrency. | [docs×9](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/GLM5.2.html) |
| `--data-parallel-address` | `str` | `None` | Address of the data parallel cluster head node. | [docs×20](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--data-parallel-backend` | `DataParallelBackend` | `"mp"` | DP backend implementation. Default 'mp'; use 'ray' for Ray clusters. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Kimi-K3.1-Pro.html) |
| `--data-parallel-rank` | `int` | `None` | Data parallel rank of this instance (headless / Ray mode). | [docs×7](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--data-parallel-rpc-port` | `int` | `None` | Fixed port for DP RPC communication. Required for multi-node DP. | [docs×18](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| [`--data-parallel-size`](data-parallel-size.md) | `int` | `1` | Number of data parallel groups. MoE experts are sharded by TP×PCP×DP. Required for multi-node EP. | [docs×39](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| `--data-parallel-size-local` | `int` | `None` | Number of DP replicas on this node. Used with data-parallel-size for multi-node DP. | [docs×20](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--data-parallel-start-rank` | `int` | `None` | Starting DP rank for this node. Multi-node DP node addressing. | [docs×16](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--decode-context-parallel-size` | `int` | `1` | Decode context parallel size. Complements PCP for decode phase. | [docs×7](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| [`--distributed-executor-backend`](distributed-executor-backend.md) | `(` | `None` | Distributed executor backend: 'mp' (single node) or 'ray' (multi-node). Official multi-node tutorials use ray. | [docs×20](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/ray.html) |
| [`--enable-expert-parallel`](enable-expert-parallel.md) | `bool` | `false` | Use expert parallelism instead of TP for MoE layers. Standard in official MoE tutorials. | [docs×45](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/ray.html) |
| `--eplb-config` | `EPLBConfig` | `"EPLBConfig()"` | Expert parallelism load balancer config (vLLM core). Ascend dynamic EPLB is via additional-config eplb_config. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/expert_parallelism_load_balancer.html) |
| `--headless` | `str` | `None` | Headless mode: no API server on this node, DP inference only. Used for multi-node DP clusters. | [docs×19](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--master-addr` | `str` | `"127.0.0.1"` | Master node address (torchrun launcher). | [docs×9](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--master-port` | `int` | `29501` | Master node port (torchrun launcher). | [docs×9](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--nnodes` | `int` | `1` | Number of cluster nodes (torchrun launcher). Passed via torchrun in official multi-node tutorials. | [docs×9](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--node-rank` | `int` | `0` | Rank of this node (torchrun launcher). | [docs×9](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| [`--pipeline-parallel-size`](pipeline-parallel-size.md) | `int` | `1` | Number of pipeline parallel groups. Used for multi-node large models, often combined with DP. | [docs×11](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/ray.html) |
| [`--prefill-context-parallel-size`](prefill-context-parallel-size.md) | `int` | `1` | Prefill context parallel (PCP) size. Speeds up long-context prefill on A2/A3. | [docs×8](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| [`--tensor-parallel-size`](tensor-parallel-size.md) | `int` | `1` | Number of tensor parallel groups. A2 tutorials use 1–8; large A3 models often 8–16. | [docs×64](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/ray.html) |
| `--all2all-backend` | `str` | `"auto"` | All2All communication backend. The Ascend tutorials use allgather_reducescatter. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Qwen3.5-397B-A17B.html) |
| `--data-parallel-external-lb` | `bool` | `false` | Use an external load balancer for data parallelism instead of the engine's built-in DP coordination. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/HY4-Flash.html) |
| `--data-parallel-multi-port-external-lb` | `bool` | `false` | With external DP load balancing, give each DP rank its own port so an external LB can target ranks. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Kimi-K3.1-Pro.html) |
| `--data-parallel-supervisor-port` | `int` | `9256` | Port the DP supervisor listens on for multi-node data-parallel rank coordination. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Kimi-K3.1-Pro.html) |
| `--device-ids` | `list` | `None` | Device IDs to use; a single id or a comma-separated list (e.g. 1,3,5,7). | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/HY4-Flash.html) |

### KV Cache & Memory

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| `--cp-kv-cache-interleave-size` | `int` | `None` | KV cache interleave size in CP mode. Tuning knob; default 1 usually suffices. | [docs×5](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Kimi-K3.1-Pro.html) |
| [`--block-size`](block-size.md) | `int` | `None` | KV cache block size. Default None (auto, typically 16); DeepSeek-V4-Pro tutorial sets 32; KVPP etc. use other values. | [docs×13](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| [`--enable-prefix-caching`](enable-prefix-caching.md) | `bool` | `None` | Prefix caching. Default None (auto per model); PD disaggregation tutorials pass --no-enable-prefix-caching on decode nodes. | [docs×34](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |
| [`--kv-cache-dtype`](kv-cache-dtype.md) | `CacheDType` | `"auto"` | KV cache dtype (fp8, int8). Used in Ascend quantized-model tutorials to save HBM. | [docs×15](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| `--kv-cache-memory-bytes` | `int` | `None` | KV cache memory limit in bytes. Finer-grained alternative to gpu-memory-utilization. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--kv-cache-dtype-skip-layers` | `list` | `[]` | Layers to skip when converting the KV-cache dtype. | [docs×3](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/MiniMax-M3.1-Flash.html) |
| `--num-gpu-blocks-override` | `int` | `None` | Override the auto-computed KV-cache block count for precise memory/concurrency control. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Kimi-K3.1-Pro.html) |
| `--offload-backend` | `str` | `"auto"` | Offload backend for weights/cache (auto lets the runtime pick, e.g. prefetch). | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Hy4.html) |
| `--offload-group-size` | `int` | `0` | Offload group size (parameters in a group are offloaded/prefetched together). | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Hy4.html) |
| `--offload-num-in-group` | `int` | `1` | Number of parameters handled at once within an offload group. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Hy4.html) |
| `--offload-params` | `list` | `[]` | Parameter names to offload (e.g. gate.weight). | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/MiniMax-M3.1-Flash.html) |
| `--offload-prefetch-step` | `int` | `1` | Prefetch step for offloaded parameters, loading weights just before use. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Hy4.html) |
| `--prefix-cache-retention-interval` | `int` | `0` | Prefix-cache retention interval; 0 keeps the default behavior. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/GLM5.3-Flash.html) |
| `--prefix-match-unit` | `int` | `None` | Minimum unit for prefix matching (token alignment granularity inside a block). | [docs×3](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Qwen3.5-397B-A17B.html) |
| `--swa-bounded-replay` | `bool` | `true` | Bounded replay for sliding-window attention (SWA), bounding KV reuse for SWA layers. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4.1-Flash.html) |
| `--use-replayssm` | `bool` | `false` | Enable replay SSM (the replay path for state-space-model layers). | [docs×4](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/GLM5.3-Flash.html) |

### Scheduling & Memory

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| [`--async-scheduling`](async-scheduling.md) | `bool` | `None` | Async scheduling. Default None (auto-on unless a pooling model, an executor without support, or ROCm DeepEP HT DBO); when on, AsyncScheduler overlaps CPU scheduling with GPU execution, avoiding utilization gaps for better latency and throughput. Disable with --no-async-scheduling. | [docs×16](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| `--disable-hybrid-kv-cache-manager` | `bool` | `"("` | Disable hybrid KV cache manager. Auto-detected by default; rarely set manually. | [docs×5](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| [`--enable-chunked-prefill`](enable-chunked-prefill.md) | `bool` | `None` | Chunked prefill. Enabled by default on vLLM main (SchedulerConfig default True), chunked by remaining max_num_batched_tokens; auto-disabled for encoder-decoder models. | [docs×13](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Pro.html) |
| [`--gpu-memory-utilization`](gpu-memory-utilization.md) | `float` | `None` | Fraction of device memory for the executor (0–1). Default None → resolves to 1.0 with extensible KV cache, else 0.92 (vLLM main source); tutorials set 0.80–0.90 explicitly. | [docs×46](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/speculative_decoding.html) |
| `--long-prefill-token-threshold` | `int` | `0` | Long prefill token threshold. Requests above this use the chunked path. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/MiniMax-M3.html) |
| `--mamba-ssm-cache-dtype` | `MambaDType` | `"auto"` | Cache dtype for Mamba/SSM models. Default auto. | [docs×4](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Qwen3.5-27B-Qwen3.6-27B.html) |
| [`--max-model-len`](max-model-len.md) | `int` | `None` | Model context length. Auto-derived from model config if unset; must be set for long-context. | [docs×52](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |
| [`--max-num-batched-tokens`](max-num-batched-tokens.md) | `int` | `None` | Max tokens per iteration. Default None (auto); the CPP dynamic-chunk guide suggests search space [8192, 16384, 24576, 32768]. | [docs×50](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |
| [`--max-num-seqs`](max-num-seqs.md) | `int` | `None` | Max sequences per iteration (concurrency cap). Default None (auto); official tutorials use 12–128, trade off memory vs latency. | [docs×47](https://docs.vllm.ai/projects/ascend/en/latest/getting_started/quick_start/online/qwen3-0.6b-310p.inc.html) |
| `--enable-batch-sharded-sampling` | `bool` | `None` | Enable batch-sharded sampling. Incompatible with PCP embedding / LM Head weight sharding. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/MiniMax-M3.1-Flash.html) |
| `--enable-eplb` | `bool` | `false` | Enable expert-parallel load balancing (EPLB). Ascend extensions live in eplb_config. | [docs×6](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4.1-Flash.html) |
| `--max-num-scheduled-tokens` | `int` | `None` | Upper bound on tokens scheduled per step (None means no extra cap). | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/MiniMax-M3.1-Flash.html) |

### Compilation & Graphs

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| `--attention-config` | `AttentionConfig` | `"AttentionConfig()"` | Attention backend and config. Sub-key indexer_kv_dtype is the KV dtype for Lightning Indexer sparse attention; since v0.30.0 {fp8, int8} derives LI-C8 and mxfp4 derives LI-C4. The int8 value is injected into the upstream domain by an Ascend platform patch (patch_indexer_kv_dtype.py; upstream has only auto/bf16/fp8/mxfp4/nvfp4). Pair with --kv-cache-dtype and keep P/D values identical. | [docs×9](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| [`--compilation-config`](compilation-config.md) | `CompilationConfig` | `"CompilationConfig()"` | torch.compile and CUDA Graph capture config. Ascend tutorials set cudagraph_mode (e.g. FULL_DECODE_ONLY) or cudagraph_capture_sizes for TTFT. | [docs×53](https://docs.vllm.ai/projects/ascend/en/latest/getting_started/quick_start/online/qwen3-0.6b-310p.inc.html) |
| [`--enforce-eager`](enforce-eager.md) | `bool` | `false` | Force eager mode (skip CUDA Graph). For first deploy/debug; disable in production for graph-capture speed. | [docs×21](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Cohere-Transcribe.html) |
| `--cudagraph-metrics` | `bool` | `false` | Collect CUDA-graph / ACL-graph metrics for graph-mode performance analysis. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/HY4-Flash.html) |

### Model & Loading

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| `--dtype` | `ModelDType` | `"auto"` | Weight dtype (auto/bfloat16/float16). Ascend quantized models often use bfloat16. | [docs×18](https://docs.vllm.ai/projects/ascend/en/latest/getting_started/quick_start/online/qwen3-0.6b-310p.inc.html) |
| `--enable-lora` | `bool` | `false` | Enable LoRA. Supported on Ascend; use with lora-modules. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/lora.html) |
| `--generation-config` | `str` | `"auto"` | Generation config (auto-loaded from model or overridden). | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--hf-overrides` | `HfOverrides` | `"{}"` | HF config overrides (JSON). For architecture tweaks like rope scaling. | [docs×4](https://docs.vllm.ai/projects/ascend/en/v0.30.0/tutorials/models/GLM5.html) |
| `--load-format` | `str` | `"auto"` | Weight load format (auto/pt/safetensors). safetensors is the default recommendation. | [docs×4](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/netloader.html) |
| `--logprobs-mode` | `LogprobsMode` | `"raw_logprobs"` | Logprobs output mode (raw_logprobs/processed_logprobs). | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/rl.html) |
| `--lora-modules` | `list[LoRAModulePath]` | `None` | LoRA modules list (JSON). Use with enable-lora. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/lora.html) |
| `--max-lora-rank` | `MaxLoRARanks` | `16` | Max LoRA rank. Caps the size of loadable LoRA adapters. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/lora.html) |
| `--model` | `str` | `"Qwen/Qwen3-0.6B"` | Model path or HF model ID. Positional, but tutorials sometimes pass it explicitly. | [docs×4](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Qwen-VL-Dense.html) |
| `--model-loader-extra-config` | `dict` | `"dict()"` | Model loader extra config. For advanced scenarios like Ascend NetLoader. | [docs×8](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| [`--quantization`](quantization.md) | `QuantizationMethods` | `None` | Weight quantization method. Ascend tutorials use 'ascend', 'deepseek_v4_fp8', 'mxfp8'; None infers from model config. | [docs×38](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| `--safetensors-load-strategy` | `SafetensorsLoadStrategy` | `"("` | safetensors load strategy (lazy/prefetch). lazy saves startup memory. | [docs×14](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| `--seed` | `int` | `0` | Random seed. Set explicitly for reproducibility tests and RL rollouts. | [docs×10](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |
| `--tokenizer-mode` | `TokenizerMode` | `"auto"` | Tokenizer mode. Set to a specific tokenizer for DeepSeek-V4/Kimi-K3 in official tutorials. | [docs×8](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| `--trust-remote-code` | `bool` | `false` | Trust custom code in model repo. Required for some models (InternVL, newer architectures). | [docs×53](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |
| `--diffusion-config` | `dict` | `None` | Diffusion-model configuration (JSON), e.g. canvas parameters for structured-decision/diffusion models. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/support_matrix/structured_decisions_models.html) |
| `--max-loras` | `int` | `1` | Maximum number of LoRAs active in a single batch. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/lora.html) |
| `--override-generation-config` | `dict` | `{}` | Override fields of the model's own generation_config (JSON). | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Qwen4-35B-A3B.html) |

### Speculative Decoding

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| [`--speculative-config`](speculative-config.md) | `dict[str, Any]` | `None` | Speculative decoding config (JSON). MTP/EAGLE3 for DeepSeek/Kimi in Ascend tutorials. | [docs×40](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/speculative_decoding.html) |

### KV Transfer & PD

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| `--ec-transfer-config` | `ECTransferConfig` | `None` | EC transfer config. For encoder cache scenarios. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/encoder_cache_offload.html) |
| [`--kv-transfer-config`](kv-transfer-config.md) | `KVTransferConfig` | `None` | KV transfer config (JSON). Core of PD disaggregation: NixlConnector/Mooncake etc. | [docs×17](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |

### Multimodal

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| `--allowed-local-media-path` | `str` | `""` | Allowed local media path prefix. For local image/video inference. | [docs×7](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--limit-mm-per-prompt` | `dict[str, int]` | `None` | Per-prompt multimodal limit (JSON). E.g. {"image":1,"video":0}. | [docs×14](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--mm-encoder-tp-mode` | `MMEncoderTPMode` | `"weights"` | MM encoder TP mode (weights/data). Tuning for vision models. | [docs×9](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--mm-processor-cache-gb` | `float` | `4` | MM processor cache size (GB). Default 4; may need increase for video models. | [docs×13](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--mm-processor-cache-type` | `MMCacheType` | `"("` | MM processor cache type (lru etc.). | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Qwen3.5-27B-Qwen3.6-27B.html) |
| `--skip-mm-profiling` | `bool` | `false` | Skip MM profiling. Speeds up startup for known models. | [docs×5](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--enable-mm-embeds` | `bool` | `false` | Allow passing multimodal embeddings directly instead of raw images/audio. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/epd_disaggregation.html) |
| `--language-model-only` | `bool` | `false` | Load only the language-model part and skip the vision/multimodal encoder. | [docs×5](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--renderer-num-workers` | `int` | `None` | Number of worker processes for multimodal rendering/preprocessing. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4.1-Flash.html) |

### Server

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| [`--additional-config`](additional-config.md) | `dict` | `"{}"` | Platform extension config (JSON). Sole entry for vLLM-Ascend's 64 feature flags — see the flags overview. | [docs×66](https://docs.vllm.ai/projects/ascend/en/latest/getting_started/quick_start/online/qwen3-0.6b-310p.inc.html) |
| `--chat-template` | `str` | `None` | Chat template path. For custom chat formats. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/SigLIP2.html) |
| `--default-chat-template-kwargs` | `dict[str, Any]` | `None` | Default chat template kwargs (JSON). E.g. enable_thinking. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/Dots3-Note.html) |
| `--enable-auto-tool-choice` | `bool` | `false` | Auto tool choice. Use with tool-call-parser. | [docs×18](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| `--enable-return-routed-experts` | `bool` | `false` | Return routed expert info. For MoE debugging/analysis. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/rl.html) |
| `--host` | `str` | `None` | API listen address. Default 127.0.0.1; use 0.0.0.0 for cluster. | [docs×47](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |
| `--port` | `int` | `8000` | API service port. Default 8000. | [docs×57](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |
| `--profiler-config` | `ProfilerConfig` | `"ProfilerConfig()"` | Profiler config (JSON). Entry for Ascend msprof profiling toolchain. | [docs×3](https://docs.vllm.ai/projects/ascend/en/v0.30.0/tutorials/models/Kimi-K2.6.html) |
| `--reasoning-parser` | `str` | `""` | Reasoning parser (deepseek_v41, glm45). Separates chain-of-thought content. | [docs×15](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4.1-Flash.html) |
| `--runner` | `RunnerOption` | `"auto"` | Runner type (generate/pooling). Default auto. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/SigLIP2.html) |
| `--served-model-name` | `str` | `None` | Model name(s) exposed in API. Can differ from path; supports aliases. | [docs×63](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/features/pd_disaggregation_mooncake_single_node.html) |
| `--tokens-only` | `bool` | `false` | Return tokens only, no text. For benchmarking/dev. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/rl.html) |
| `--tool-call-parser` | `str` | `None` | Tool call parser (deepseek_v4, glm47). Use with enable-auto-tool-choice. | [docs×15](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/DeepSeek-V4-Flash.html) |
| `--enable-prompt-tokens-details` | `bool` | `false` | Return prompt-token details in responses (useful for accounting and usage checks). | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/MiniMax-M3.1-Flash.html) |
| `--enable-request-id-headers` | `bool` | `false` | Echo the request ID in response headers for request tracing. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/MiniMax-M3.1-Flash.html) |
| `--enable-scale-out` | `bool` | `false` | Enable server scale-out behavior (defaults to the VLLM_SERVER_DEV_MODE env). | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/rl.html) |
| `--shutdown-timeout` | `int` | `0` | Graceful-shutdown timeout in seconds; 0 means do not wait. Some features (e.g. the shared Engram pool) require it to be > 0. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/qwen_shared_ple.html) |
| `--watchdog-config` | `dict` | `{}` | Watchdog configuration (JSON) to detect hangs and dump state. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/configuration/unified_output_directory.html) |

### RL Training

| Argument | Type | Default | Description | Official docs |
|---|---|---|---|---|
| `--ec-manager-config` | `EcManagerConfig` | `None` | Encoder cache manager config. Capacity/eviction policy for multimodal encoder cache. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/configuration/encoder_cache_manager.html) |
| `--enable-sleep-mode` | `bool` | `false` | Sleep mode. Frees HBM for the trainer during RL training, at the cost of wakeup latency. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/rl.html) |
| `--engram-config` | `EngramConfig` | `None` | Engram config. Ascend-specific graph optimization mode. | [docs×1](https://docs.vllm.ai/projects/ascend/en/v0.30.0/tutorials/models/DeepSeek-V4.1-Flash.html) |
| `--weight-transfer-config` | `WeightTransferConfig` | `None` | Weight transfer config (JSON). For rollout→train weight sync in RL. | [docs×2](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/rl.html) |
| `--enable-trace-replay` | `bool` | `false` | Enable trace replay (used in RL workflows). | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/rl.html) |
| `--return-sampling-mask` | `bool` | `false` | Return the sampling mask in the output for RL training. | [docs×1](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/rl.html) |
<!-- EA_TABLE_END -->

## Topic: KV pooling (Ascend Store)

**KV pooling** (KV Cache Pool / Ascend Store) is cross-node KV-cache pooling storage: the KV cache is written to an external backend (mooncake / memcache / yuanrong) and shared across vLLM instances under PD disaggregation, so identical prefixes skip redundant prefill. It is **not an `--additional-config` flag** — which is why it is absent from the feature-flags overview. The entry point is the [`--kv-transfer-config`](kv-transfer-config.md) `AscendStoreConnector` on this page:

| What you want to configure | Where |
|---|---|
| Connector fields (`backend` / `use_layerwise` / `lookup_rpc_port`) | [kv-transfer-config detail page](kv-transfer-config.md), "KV 池化" section: per-field breakdown + full example |
| Pooling + P2P transport combined (`MultiConnector`) | Same as above |
| Layerwise-transfer debug logging | Flag [`kv_pool_range_debug`](../flags/kv-pool-range-debug.md) |
| Concepts, architecture, deployment details | Official [KV Cache Pool (Ascend Store)](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/kv_cache_pool_ascend_store.html) · [Mooncake layerwise pooling](https://docs.vllm.ai/projects/ascend/en/latest/user_guide/feature_guide/mooncake_layerwise_adaptation_and_optimization.html) |

## Recommended combos (from official tutorials)

| Scenario | Typical args |
|---|---|
| Single-card A2 small model | `--tensor-parallel-size 1 --max-model-len 32768 --gpu-memory-utilization 0.9 --max-num-seqs 32` |
| MoE large model EP | `--enable-expert-parallel --data-parallel-size N --tensor-parallel-size M` (M×DP = experts) |
| Long context | `--max-model-len <big> --enable-chunked-prefill --max-num-batched-tokens 16384+` |
| PD disaggregation | `--kv-transfer-config '{...}' --enable-prefix-caching/--no-enable-prefix-caching` per node |
| Production | Drop `--enforce-eager` (enable CUDA Graph); set `--compilation-config` capture policy |

For full commands and per-model deployment guides, see the official tutorials: [Model Deployment Tutorials](https://docs.vllm.ai/projects/ascend/en/latest/tutorials/models/index.html).

## How this data is verified

- **Existence**: all 111 args are defined via `add_argument()` in vLLM source.
- **Ascend context**: every arg appears in ≥1 real command line in official docs (`doc_count` shows file count).
- **Defaults**: extracted from `EngineArgs`/`FrontendArgs` dataclasses and `vllm/config/*.py`; `None` means "auto-infer" or "unset".
- **Descriptions**: faithful translations of official help text plus observed usage in official tutorials — everything is traceable.
