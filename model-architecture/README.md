# vLLM Ascend 模型结构图鉴

一套可离线阅读的技术文档与交互图，覆盖从 Llama 骨架到 DeepSeek/Kimi/GLM/MiniMax 变体的模型结构，以及 vLLM 模型层抽象与 vllm-ascend NPU 适配。

## 打开

在线版：<https://tanjiangshan.github.io/vllm-ascend-hub/model-architecture/>

本地版：直接用 Chrome 或 Edge 打开 `index.html`。不需要 HTTP 服务、Node、Python、CDN、在线字体或其他远程资源。

## 发布

本站是聚合站 `tanjiangshan/vllm-ascend-hub` 的子目录，与门户页一起由 GitHub Pages 托管。在 `vllm-learn` 仓库根目录执行：

```bash
scripts/deploy-hub.sh model-architecture
```

脚本以浅克隆方式拉取远端、rsync 同步门户与本目录后提交推送，只同步指定 demo，不影响其他子站。

`.nojekyll` 用于关闭 Jekyll 处理，保持资源按原样发布。

## 内容结构

1. 认知升级：vLLM 语境下的"模型结构"是什么
2. Llama 骨架精读：类组成、forward 数据流、四个锚点
3. Attention 委托链：模型 → Attention → backend → 计算
4. Linear 家族与张量并行：四种切分方式对比
5. Norm、RoPE 与能力协议：CustomOp 扩展点与 28 个 Protocol
6. vllm-ascend 改装套路：注册机制与四种改装手段
7. 模型对比：Llama → Qwen → DeepSeek（MLA、MoE）
8. 模型对比：GLM → Kimi → MiniMax（线性注意力、稀疏注意力）
9. 动手验证：断点位置、调试命令、CPU 替代方案
10. 举一反三：三遍法读新模型

## 代码版本基线

- vllm: commit `87cb835db2`
- vllm-ascend: commit `043f92bdc`

## 交互

- 章节导航、阅读进度、折叠区、代码复制、浅色打印
- 顶部"切换浅色 / 切换暗色"按钮：默认暗色，可切换浅色；打印统一使用浅色主题
- 模型对比矩阵：可交互查看各模型的结构差异
- 术语弹窗：点击带下划线的术语查看详细解释

## 离线约束

- 所有 CSS、JS、SVG、字体均为本地相对路径
- 不使用 `fetch`、ES Module 动态加载、CDN 或在线字体
- Noto Sans SC 可变字体和 OFL 许可证随包提供（复用投机推理图鉴的字体文件）
- 外部链接只用于溯源，不影响页面运行

## 文件

```text
model-architecture/
├── .nojekyll
├── index.html
├── css/style.css
├── js/data.js
├── js/app.js
├── assets/fonts/ → ../speculative-decoding/assets/fonts/
└── README.md
```
