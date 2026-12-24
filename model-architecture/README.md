# vLLM Ascend 模型结构图鉴

> **状态：Demo** — 内容仍在迭代，用于演示学习路径与结构导读的组织方式，尚未作为正式文档发布。

多页面静态技术文档，覆盖从 Llama 骨架到 DeepSeek/Kimi/GLM/MiniMax 变体的模型结构，以及 vLLM 模型层抽象与 vllm-ascend NPU 适配。

## 打开

在线版：<https://tanjiangshan.github.io/vllm-ascend-hub/model-architecture/>

本地版：直接用 Chrome 或 Edge 打开 `index.html`。不需要 HTTP 服务、Node、Python、CDN、在线字体或其他远程资源。

## 发布

本站是聚合站 `tanjiangshan/vllm-ascend-hub` 的子目录，与门户页一起由 GitHub Pages 托管。

`.nojekyll` 用于关闭 Jekyll 处理，保持资源按原样发布。

## 内容结构

按六个学习阶段组织，每个阶段一个目录：

### 01 基础认知（foundation/）
- 三层认知：网络骨架 → 框架抽象 → 能力协议
- 学习路径与先修知识

### 02 Llama 骨架（llama/）
- 类组成树：LlamaForCausalLM → LlamaModel → LlamaDecoderLayer → Attention + MLP
- Forward 数据流：从 input_ids 到 logits 的完整 shape 标注
- 四个锚点：fused add+RMSNorm、Attention 委托、并行切法、权重映射

### 03 框架抽象（abstraction/）
- Attention 委托链：模型 → Attention 类 → backend 选择 → 计算
- Linear 家族：ColumnParallel / MergedColumnParallel / QKVParallel / RowParallel
- Norm 与 RoPE：CustomOp 扩展点、RoPE 变体家族
- 能力协议：28 个 Protocol 按 6 组功能分组

### 04 vllm-ascend 适配（adaptation/）
- 注册机制：register_model() 与 OOT 接管
- 四种改装手段：继承 / 模块替换 / 算子替换 / 自定义 Attention
- 目录化组织：deepseek_v4、kimi_k3、qwen4_exp 的目录结构

### 05 模型对比（models/）
- 六模型 × 八特性对比矩阵
- Llama → Qwen → DeepSeek：MLA、DeepSeekMoE
- GLM → Kimi → MiniMax：KDA、混合注意力、Lightning Attention

### 06 动手实践（practice/）
- 断点调试：启动命令、断点位置、CPU 替代方案
- 三遍法：骨架 → 变体 → 适配
- 产出检查表（可交互勾选）

## 代码版本基线

- vllm: commit `87cb835db2`
- vllm-ascend: commit `043f92bdc`

## 交互

- 章节导航、阅读进度、代码复制、浅色打印
- 顶部"切换浅色 / 切换暗色"按钮：默认暗色，可切换浅色
- 检查清单：点击勾选，标记完成状态
- 上一页 / 下一页导航

## 离线约束

- 所有 CSS、JS、SVG、字体均为本地相对路径
- 不使用 `fetch`、ES Module 动态加载、CDN 或在线字体
- Noto Sans SC 可变字体复用投机推理图鉴的字体文件
- 外部链接只用于溯源，不影响页面运行

## 文件

```text
model-architecture/
├── .nojekyll
├── index.html                  # 首页：学习路径总览
├── css/style.css               # 共享样式
├── js/app.js                   # 共享脚本
├── foundation/                 # 阶段一：基础认知
│   ├── index.html
│   ├── three-layers.html
│   └── learning-path.html
├── llama/                      # 阶段二：Llama 骨架
│   ├── index.html
│   ├── class-tree.html
│   ├── dataflow.html
│   └── anchors.html
├── abstraction/                # 阶段三：框架抽象
│   ├── index.html
│   ├── attention.html
│   ├── linear.html
│   ├── norm-rope.html
│   └── protocols.html
├── adaptation/                 # 阶段四：vllm-ascend 适配
│   ├── index.html
│   ├── register.html
│   ├── methods.html
│   └── directory.html
├── models/                     # 阶段五：模型对比
│   ├── index.html
│   ├── llama-qwen-deepseek.html
│   └── glm-kimi-minimax.html
├── practice/                   # 阶段六：动手实践
│   ├── index.html
│   ├── debug.html
│   └── three-pass.html
└── README.md
```
