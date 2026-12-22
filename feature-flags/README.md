# vLLM Ascend 特性开关图鉴

在线版：<https://tanjiangshan.github.io/vllm-ascend-hub/feature-flags/>

74 个特性开关、111 个引擎参数、9 条专题学习路径。包含机制图、配置决策、KVPP / EPLB / 图模式交互演示、PD 配置检查器和验收指标计算器。

## 离线打开

直接用 Chrome 或 Edge 打开 `index.html`。不需要 HTTP 服务、Node、Python、CDN 或在线字体。搜索数据嵌入 `js/data.js`，运行时不使用 `fetch()`。

## 数据源与构建

- `../data/flags/*.yaml`：开关的单一事实来源。
- `../data/engine-args.yaml`：引擎参数单一事实来源。
- `../handbook-v1/`：原 MkDocs 手册的完整历史与正文，作为迁移参考；不再用于线上构建。
- `../scripts/atlas_content.py`：专题学习路径与解释性内容。
- `../scripts/build_feature_flags.py`：生成静态 HTML 与嵌入式搜索索引。

在 hub 根目录执行：

```bash
pip install -r requirements.txt
python scripts/build_feature_flags.py
python scripts/check_feature_flags.py
```

生成器会校验 74 个开关与 111 个参数的数量。修改 YAML 后必须重新构建并提交生成物。

## 验证

```bash
python scripts/check_feature_flags.py
node --check feature-flags/js/atlas.js
```

静态检查覆盖内部链接、锚点、本地资源、空文件、远程运行时依赖与搜索记录数。发布前还应在浏览器中验证中文搜索、前导 `--` 搜索、交互演示、移动端、打印和 `file://` 离线阅读。

## 内容边界

- 默认值、版本支持和部署约束来自 YAML 与正文出处，不在交互脚本中另造配置。
- 配置决策器只提供学习导航，不生成“最佳配置”，也不替代当前版本的启动校验。
- 已移除开关保留页面用于迁移，首屏明确标注，不建议新部署照搬。
- 英文参考页保留原手册内容；交互学习路径当前以中文为主，结构化数据双语共享。
