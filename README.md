# Frontier · 人工智能前沿放映厅

每条中文动画短片从一个正在发生的变化出发。看完可以继续追原文，也可以跳去陌生领域。首期收录十二条独立影片，涉及研究实验、作者亲述和开源实践。

## 直接播放

在仓库根目录运行 `python -m http.server 3000 --directory dist`，用浏览器访问 <http://localhost:3000>。静态托管目录为 [dist](dist/)。视频已随仓库提供。页面通过网络请求读取片单，直接双击本地网页无法加载片单。

- 「发现」提供精选和片库，可以按类型、方向或关键词查找。按 `/` 搜索，按 `Esc` 退出弹窗。
- 片名下方列出原始出处的作者、日期、核心变化和延伸问题。展开说明可访问原始材料。动画只作解释。
- 收藏、历史和进度保存在当前浏览器。「换个方向」优先挑尚未看过且主方向不同的短片。

## 编辑入口

|要做什么|从这里开始|
|---|---|
|了解为什么这样做|[设计问答](docs/grill.md) · [用语表](GLOSSARY.md) · [决策记录](docs/adr/)|
|发散选题|运行 `python studio/check.py topics`，参考[问题种子](docs/questions.txt)|
|制作与更新|[工作流和验收](docs/workflow.md) · [编辑原则](AGENTS.md) · [片单](dist/films.json)|
|检查已有成片|安装 FFmpeg 后运行 `python studio/check.py --deep --links`|

## 素材与工具

动画由 [studio](studio/) 中的 Python 绘图程序逐帧生成。封面由 OpenAI 图像生成工具创作。普通话旁白通过 [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) 运行 [MeloTTS](https://github.com/myshell-ai/MeloTTS)。页面标题使用 [Noto Sans CJK](https://github.com/notofonts/noto-cjk) 的简体中文粗黑字子集，附[字体许可](dist/font-license.txt)。各片的论文、作者文章和项目在片单中逐条标注。

网站与内容由同一份静态目录发布。没有自动更新计划。仓库不保存账户凭据和网站访问数据。
