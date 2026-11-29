# 今日免费模型

每天更新的可注册免费模型清单：哪些渠道现在真的能免费调 DeepSeek / Kimi / GLM，限额多少、要什么条件、哪家已经失效——打开网页一眼就知道。

🌐 在线查看：https://appstoy.github.io/free-models/

## 更新机制

- 每天 08:00 / 20:00 左右更新一次：复核各家官网价格页，并巡查 Instagram / Threads / Facebook / X 近几天的免费模型分享，逐条核对后收录。
- 好用的收录，失效的移入“已失效”区，带充值门槛、名不副实或无法证实的记入“已排除”区。
- 每条都带核对日期；免费额度随时会变，注册前以各家官网为准。

## 本仓库内容

- `index.html`：网站页面（由 `generate.py` 从 `data.json` 生成，请勿直接手改）。
- `data.json`：当前清单的原始数据。
- `generate.py`：从 `data.json` 生成 `index.html` 的脚本：`python3 generate.py`。

## 防坑提醒

- 不要把敏感内容发给免费中转渠道。
- 任何“共享 key”“扫码领 key”都不要用。
- DeepSeek 官方 API 本身没有免费套餐；OpenRouter 的免费 DeepSeek 条目已下线。

维护：Appstoy（https://appstoy.com）
