#!/usr/bin/env python3
"""Generate index.html for the free-models GitHub Pages site from data.json.

Usage: python3 generate.py  (run inside the site directory)
Reads data.json, writes index.html. Safe to re-run: output is deterministic.
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "data.json")
OUT_PATH = os.path.join(HERE, "index.html")

# 点击计数 Worker（Cloudflare Worker + KV，见同目录 worker.js）。
# 部署后填入实际地址，如 "https://free-models-go.xxx.workers.dev"；
# 留空时页面不显示点击数、不统计，点击链接保持直链——同步任务可安全照常跑。
WORKER_BASE = "https://free-models-go.appstoy.workers.dev"

CATEGORIES = [
    ("top", "首选", "已在官网核对、真正免费可用的渠道，先从这里挑。"),
    ("tight", "限额较紧", "能用，但限额小或速度慢，适合轻量试用。"),
    ("onetime", "一次性额度", "一次性赠金或限时免费，用完即止。"),
    ("conditional", "有条件免费", "免费但有附加条件（地区、余额、客户端限制等），先看清再注册。"),
    ("dead", "已失效 · 别踩坑", "已经确认失效或下线，别再按老教程去找。"),
    ("excluded", "已排除 · 核对后没收录", "社媒上传得很凶，但实测有充值门槛、名不副实或无法证实，特意记下来避免重复踩坑。"),
]


def esc(s):
    return html.escape(s or "")


def short_update(summary, limit=340):
    """最近一次更新只留几句：summary 完整保留（一般 300 字左右），超长时在句号/分号处断开，changes 明细不上页面。"""
    s = (summary or "").strip()
    if len(s) <= limit:
        return s
    cut = max(s.rfind("。", 0, limit), s.rfind("；", 0, limit))
    if cut > 0:
        return s[: cut + 1] + "…"
    return s[:limit].rstrip() + "…"


def render_provider(p):
    model_ids = ""
    if p.get("modelIds"):
        chips = "".join(
            '<button class="chip" data-copy="%s" title="点一下复制">%s</button>'
            % (esc(mid.strip()), esc(mid.strip()))
            for mid in p["modelIds"].split("·")
        )
        model_ids = '<div class="row"><span class="label">模型 ID</span><span class="chips">%s</span></div>' % chips
    clicks = ""
    if WORKER_BASE:
        clicks = '<div class="clicks">点击 <span class="click-count" data-u="%s">–</span> 次</div>' % esc(p["url"])
    return (
        '<article class="card">'
        '<div class="card-head"><h3>%s</h3><a class="go" href="%s" target="_blank" rel="noopener">去注册 ↗</a></div>'
        '<div class="row"><span class="label">模型</span><span>%s</span></div>'
        '%s'
        '<div class="row"><span class="label">限额</span><span>%s</span></div>'
        '<div class="row"><span class="label">注册条件</span><span>%s</span></div>'
        '<div class="note">%s</div>'
        '<div class="verified">核对于 %s</div>'
        '%s'
        "</article>"
        % (
            esc(p["name"]),
            esc(p["url"]),
            esc(p["models"]),
            model_ids,
            esc(p["limits"]),
            esc(p["signup"]),
            esc(p["note"]),
            esc(p["verifiedOn"]),
            clicks,
        )
    )


def main():
    with open(DATA_PATH, encoding="utf-8") as f:
        data = json.load(f)
    providers = data["providers"]
    by_cat = {key: [p for p in providers if p["category"] == key] for key, _, _ in CATEGORIES}

    sections = []
    for key, title, desc in CATEGORIES:
        items = by_cat.get(key, [])
        if not items:
            continue
        cards = "\n".join(render_provider(p) for p in items)
        sections.append(
            '<section><h2>%s <span class="count">%d 家</span></h2><p class="desc">%s</p><div class="grid">%s</div></section>'
            % (esc(title), len(items), esc(desc), cards)
        )

    last = data.get("lastRun", {})
    summary = short_update(last.get("summary", ""))
    generated = data.get("generatedAt", "")

    # 点击计数 JS：WORKER_BASE 为空时不注入，页面与原来完全一致。
    worker_js = ""
    if WORKER_BASE:
        worker_js = """
// 点击计数：点“去注册”时用 beacon 向 Worker 记一次数；页面加载时读回各渠道点击数。
var WORKER_BASE = "%s";
document.querySelectorAll('a.go').forEach(function(a){
  a.addEventListener('click', function(){
    try { navigator.sendBeacon(WORKER_BASE + '/count', JSON.stringify({url: a.getAttribute('href')})); } catch(e){}
  });
});
fetch(WORKER_BASE + '/stats').then(function(r){ return r.json(); }).then(function(stats){
  document.querySelectorAll('.click-count').forEach(function(el){
    var n = stats[el.getAttribute('data-u')];
    el.textContent = (typeof n === 'number' ? n : 0);
  });
}).catch(function(){});
""" % WORKER_BASE

    page = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>今日免费模型 · 每天更新的可注册免费模型清单</title>
<meta name="description" content="每天更新的可注册免费模型清单：SandBase、TokenRouter、Runcrate 等免费 DeepSeek / Kimi / GLM 渠道，附限额、注册条件与核对日期。">
<style>
:root{--bg:#f6f7f9;--card:#fff;--text:#1a1d21;--muted:#5f6b76;--line:#e3e7eb;--accent:#0b6cff;--warn:#b45309}
*{box-sizing:border-box}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;background:var(--bg);color:var(--text);line-height:1.6}
header{background:#111827;color:#fff;padding:28px 20px 24px}
.wrap{max-width:960px;margin:0 auto;padding:0 16px}
header h1{margin:0 0 8px;font-size:26px;line-height:1.3}
header p{margin:4px 0;color:#cbd5e1;font-size:14px}
.badge{display:inline-block;background:#1f2937;border:1px solid #374151;color:#d1d5db;border-radius:999px;padding:2px 10px;font-size:12px;margin-right:6px}
main{padding:8px 0 40px}
section{margin-top:28px}
h2{font-size:20px;margin:0 0 4px}
.count{font-size:13px;color:var(--muted);font-weight:400}
.desc{color:var(--muted);font-size:14px;margin:0 0 14px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:640px){.grid{grid-template-columns:1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
.card-head{display:flex;justify-content:space-between;align-items:center;gap:10px}
.card-head h3{margin:0;font-size:17px}
.go{flex:none;color:var(--accent);text-decoration:none;font-size:14px}
.row{display:flex;gap:8px;margin-top:8px;font-size:14px}
.label{flex:none;width:64px;color:var(--muted)}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:12px;background:#eef4ff;border:1px solid #c7dbff;border-radius:6px;padding:3px 8px;cursor:pointer;word-break:break-all;text-align:left}
.chip.copied{background:#dcfce7;border-color:#86efac}
.note{margin-top:10px;font-size:13px;color:#374151;background:#f8fafc;border-left:3px solid #cbd5e1;padding:8px 10px;border-radius:0 8px 8px 0}
.verified{margin-top:8px;font-size:12px;color:var(--muted)}
.clicks{margin-top:6px;font-size:12px;color:var(--muted)}
.update{background:#fffbeb;border:1px solid #fde68a;border-radius:12px;padding:14px 16px;margin-top:24px;font-size:14px}
.update h2{font-size:16px}
.promo{background:#eff6ff;border:1px solid #bfdbfe;border-radius:12px;padding:14px 16px;margin-top:16px;font-size:14px}
.promo h2{font-size:16px;margin:0 0 8px}
.promo .links{display:flex;flex-wrap:wrap;gap:8px}
.promo a{display:inline-block;background:#fff;border:1px solid #bfdbfe;border-radius:999px;padding:6px 14px;color:var(--accent);text-decoration:none;font-size:14px}
footer{margin-top:36px;border-top:1px solid var(--line);padding-top:16px;font-size:13px;color:var(--muted)}
footer a{color:var(--accent)}
</style>
</head>
<body>
<header><div class="wrap">
<h1>今日免费模型</h1>
<p>每天更新的可注册免费模型清单：哪些渠道现在真的能免费调 DeepSeek / Kimi / GLM，限额多少、要什么条件、哪家已经失效——进来一眼就知道。</p>
<p><span class="badge">每天 08:00 / 20:00 左右更新</span><span class="badge">数据更新于 %s</span></p>
</div></header>
<main><div class="wrap">
<div class="update"><h2>最近一次更新</h2><p>%s</p></div>
<div class="promo"><h2>更多来自 Appstoy</h2><div class="links"><a href="https://appstoy.com/" target="_blank" rel="noopener">博客 · appstoy.com</a><a href="https://www.youtube.com/@appstoy_Official" target="_blank" rel="noopener">YouTube 频道</a><a href="https://x.com/appstoyOfficial" target="_blank" rel="noopener">X · @appstoyOfficial</a><a href="https://api.appstoy.com/dashboard" target="_blank" rel="noopener">appstoy官方AI中转站</a></div></div>
%s
<footer>
<p>防坑提醒：免费额度随时会变，注册前以各家官网价格页为准；不要把敏感内容发给免费中转渠道；任何“共享 key”“扫码领 key”都不要用。</p>
<p>目录站（可自己查最新情况）：<a href="https://aifree.dev" target="_blank" rel="noopener">aifree.dev</a> · <a href="https://llmperks.com" target="_blank" rel="noopener">llmperks.com</a> · <a href="https://freedeepseek.surge.sh" target="_blank" rel="noopener">freedeepseek.surge.sh</a> · <a href="https://freeaicredits.deed.page" target="_blank" rel="noopener">freeaicredits.deed.page</a></p>
<p>维护：Appstoy（<a href="https://appstoy.com" target="_blank" rel="noopener">appstoy.com</a>）· 数据来自各家官网与社媒分享的逐条核对 · 仓库：<a href="https://github.com/appstoy/free-models" target="_blank" rel="noopener">appstoy/free-models</a></p>
</footer>
</div></main>
<script>
document.querySelectorAll('.chip').forEach(function(btn){
  btn.addEventListener('click', function(){
    var text = btn.getAttribute('data-copy');
    function done(){ btn.classList.add('copied'); var old = btn.textContent; btn.textContent = '已复制'; setTimeout(function(){ btn.classList.remove('copied'); btn.textContent = old; }, 1200); }
    if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(done, function(){ fallback(); }); }
    else { fallback(); }
    function fallback(){ var ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); done(); } catch(e){} document.body.removeChild(ta); }
  });
});
%s
</script>
</body>
</html>
""" % (
        esc(generated),
        esc(summary),
        "\n".join(sections),
        worker_js,
    )

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(page)
    print("wrote %s (%d bytes, %d providers)" % (OUT_PATH, len(page.encode("utf-8")), len(providers)))


if __name__ == "__main__":
    main()
