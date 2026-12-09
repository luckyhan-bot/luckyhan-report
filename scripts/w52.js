// 52주 최고가·최저가 → data/w52.json  {asof, v: {code: [최고, 최저]}}
// 리포트에 나온 모든 종목(data/YYYY-MM-DD.json)을 네이버 모바일 종목 페이지로 열어, 페이지가 불러오는
// realTime 데이터의 KRX 52주 최고·최저(수정주가, 장중 기준)를 읽는다. 매일 build.py 뒤에 돌린다.
//   node scripts/w52.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const codes = new Set();
  for (const f of fs.readdirSync(path.join(ROOT, 'data')).filter(f => /^\d{4}-\d\d-\d\d\.json$/.test(f)))
    for (const s of JSON.parse(fs.readFileSync(path.join(ROOT, 'data', f), 'utf8')).stocks || []) codes.add(s.code);
  const out = path.join(ROOT, 'data', 'w52.json');
  let prev = {}; try { prev = JSON.parse(fs.readFileSync(out, 'utf8')).v || {}; } catch (e) {}
  const browser = await chromium.launch();
  const list = [...codes], v = {}; let i = 0, ok = 0;
  await Promise.all(Array.from({ length: 6 }, async () => {
    const p = await browser.newPage();
    while (i < list.length) {
      const code = list[i++]; let got = null;
      const h = async r => {
        if (!r.url().includes('/front-api/realTime/unified')) return;
        try {
          const x = (((await r.json()).result || {}).items || {})[code]; if (!x) return;
          const k = (x.krxNxtPriceSourceInfo || {}).krx || x.krxNxtIntegratedPriceInfo || x;
          if (k.highPriceOf52Weeks) got = [+k.highPriceOf52Weeks, +k.lowPriceOf52Weeks];
        } catch (e) {}
      };
      p.on('response', h);
      await p.goto(`https://m.stock.naver.com/domestic/stock/${code}/total`, { waitUntil: 'networkidle', timeout: 45000 }).catch(() => {});
      for (let t = 0; t < 10 && !got; t++) await sleep(200);
      p.off('response', h);
      if (got) { v[code] = got; ok++; } else if (prev[code]) v[code] = prev[code];   // 실패하면 어제 값 유지
    }
    await p.close();
  }));
  await browser.close();
  const kst = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
  fs.writeFileSync(out, JSON.stringify({ asof: kst, v }));
  console.log(`52주: data/w52.json | 새로 읽음 ${ok}/${list.length}${Object.keys(v).length > ok ? ` (어제 값 유지 ${Object.keys(v).length - ok})` : ''}`);
})();
