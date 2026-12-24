# vLLM Ascend 技术资料站

<https://tanjiangshan.github.io/vllm-ascend-hub/>

三个纯静态、可离线阅读的中文技术子站：

- [投机推理技术图鉴](speculative-decoding/)：MTP、DFlash、DSpark、DFlash2 的算法结构、公开 NPU 证据与昇腾部署验收。
- [特性开关图鉴](feature-flags/)：74 个特性开关、111 个引擎参数、9 条专题学习路径，含机制图、配置决策、交互演示和验收排障。
- [模型结构图鉴](model-architecture/) **（Demo）**：从 Llama 骨架到 DeepSeek/Kimi/GLM/MiniMax 变体，从 vLLM 模型层抽象到 vllm-ascend NPU 适配。含类组成图、数据流标注、结构对比矩阵。

## 仓库结构

```text
index.html                 # 门户
speculative-decoding/      # 手写单页图鉴
feature-flags/             # 生成后的静态手册，可直接打开
model-architecture/        # 手写单页图鉴
handbook-v1/               # 原独立手册的完整历史与迁移参考
data/                      # 当前开关与引擎参数 YAML 数据源
scripts/                   # 生成、静态检查与溯源审计
requirements.txt           # 构建依赖
```

原 `tanjiangshan/vllm-ascend-feature-flag-handbook` 的 35 个历史提交已通过 `git filter-repo` 保留到 `handbook-v1/` 并合并进本仓库。旧独立站只承担跳转，不再维护另一份内容。

## 构建特性开关图鉴

```bash
pip install -r requirements.txt
python scripts/build_feature_flags.py
python scripts/check_feature_flags.py
```

生成的 `feature-flags/` 会随仓库提交，GitHub Pages 直接发布，无线上构建依赖。两个子站均不使用 CDN、远程字体或运行时 `fetch()`，可整目录离线打开。
