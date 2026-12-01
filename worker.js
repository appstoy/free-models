// free-models 点击计数 Worker（Cloudflare Workers + KV，免费额度）
//
// 两个接口：
//   POST /count  {"url": "https://..."}  -> 把该链接的点击数 +1，返回 {ok, count}
//   GET  /stats                        -> 返回全部链接的点击数 {"https://...": n}
//
// 页面上的“去注册”链接保持直链（不经跳转，无延迟、无开放重定向风险）；
// 点击时用 navigator.sendBeacon() 发一条计数，页面加载时 GET /stats 把数字填回卡片。
// KV 免费额度：每天 1000 次写入（每次点击 = 1 次写入），读不限量级够用；
// 若日点击超过 1000 次，写入会失败（计数停涨、链接不受影响），届时升级 Workers Paid（$5/月）即可。
//
// 部署（见 README / 部署说明）：绑定一个 KV namespace，变量名 CLICKS。

export default {
  async fetch(request, env, ctx) {
    const cors = {
      "Access-Control-Allow-Origin": "*",
      "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
      "Access-Control-Allow-Headers": "Content-Type",
    };
    if (request.method === "OPTIONS") {
      return new Response(null, { headers: cors });
    }

    const url = new URL(request.url);

    if (url.pathname === "/count" && request.method === "POST") {
      let body = {};
      try {
        body = await request.json();
      } catch (e) {
        return new Response("bad json", { status: 400, headers: cors });
      }
      const target = String(body.url || "").trim();
      if (!target.startsWith("https://") || target.length > 512) {
        return new Response("bad url", { status: 400, headers: cors });
      }
      const key = "u:" + target;
      const cur = parseInt((await env.CLICKS.get(key)) || "0", 10) || 0;
      ctx.waitUntil(env.CLICKS.put(key, String(cur + 1)));
      return new Response(JSON.stringify({ ok: true, count: cur + 1 }), {
        headers: { ...cors, "Content-Type": "application/json" },
      });
    }

    if (url.pathname === "/stats" && request.method === "GET") {
      const list = await env.CLICKS.list({ prefix: "u:" });
      const out = {};
      await Promise.all(
        list.keys.map(async (k) => {
          out[k.name.slice(2)] = parseInt((await env.CLICKS.get(k.name)) || "0", 10) || 0;
        })
      );
      return new Response(JSON.stringify(out), {
        headers: {
          ...cors,
          "Content-Type": "application/json",
          "Cache-Control": "public, max-age=60",
        },
      });
    }

    return new Response("free-models click counter", { status: 200, headers: cors });
  },
};
