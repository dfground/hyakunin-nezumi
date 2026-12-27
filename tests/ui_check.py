"""画面の確認。実行: python3 tests/ui_check.py [画像の保存先]
エラーがないこと、100首すべての札と問題が見切れないこと、1回を最後まで遊べることを見る。"""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../app/src/main/assets")
OUT = sys.argv[1] if len(sys.argv) > 1 else None

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=ROOT))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_port}/index.html"

# 札と問題の文字が枠の内側にあり、隣の行と重ならず、画面の外に出ていないか
FIT = """() => { const bad = [];
 for (const box of document.querySelectorAll('.card,#q,#full')) { if (!box.getClientRects().length) continue; const b = box.getBoundingClientRect(), edge = box.id ? 0 : parseFloat(getComputedStyle(box).borderTopWidth);
  if (b.left < 0 || b.right > innerWidth || b.top < 0 || b.bottom > innerHeight) bad.push('画面の外 ' + box.textContent);
  for (const e of box.querySelectorAll('span,rt')) { const r = e.getBoundingClientRect();
   if (r.left < b.left + edge - .5 || r.right > b.right - edge + .5 || r.top < b.top + edge - .5 || r.bottom > b.bottom - edge + .5) bad.push('枠の外 ' + e.textContent); }
  const s = [...box.querySelectorAll('span')].map(e => e.getBoundingClientRect());
  s.forEach((r, i) => { if (i && r.right > s[i - 1].left + 1) bad.push('重なり ' + box.textContent); }); }
 return bad; }"""

with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
    for name, w, h in [("phone", 360, 640), ("tall", 360, 760), ("portrait", 800, 1232), ("landscape", 1280, 752)]:
        ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce", has_touch=True)
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "favicon" not in m.location.get("url", "") else None)
        def look(tag):
            assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), (name, tag)
            over = pg.evaluate("[...document.querySelectorAll('main *')].filter(e => e.getClientRects().length && !e.closest('svg,.card,#q,#full') && (e.getBoundingClientRect().right > innerWidth + 1 || e.getBoundingClientRect().left < -1 || (e.matches('button') && e.scrollWidth > e.clientWidth + 1))).map(e => e.outerHTML.slice(0, 90))")
            assert not over, (name, tag, over)
            if OUT: pg.screenshot(path=f"{OUT}/{name}_{tag}.png")
        def tap(ok):
            q = pg.evaluate("game.queue[0][0]"); sel = f'.card[data-n="{q}"]' if ok else f'.card:not([data-n="{q}"]) >> nth=0'
            assert pg.locator(".card").count() == 6; pg.click(sel); return q
        def answer(ok, q):
            """取ると答えの画面だけになり、正しい歌が出る"""
            assert pg.is_visible("#answer") and pg.is_hidden("#play") and pg.inner_text("#mark") == ("正解" if ok else "お手つき")
            assert pg.inner_text("#by").startswith(f"{q}番 ")
            assert pg.evaluate("q => document.querySelector('#note').innerHTML === ruby(NOTES[q - 1])", q)
            assert pg.locator(f"#act use[href='#{'happy' if ok else 'dizzy'}']").count() == 1
            assert pg.evaluate("q => document.querySelector('#full').textContent === lines(POEMS[q - 1][1]).replace(/<[^>]+>/g, '')", q)

        pg.goto(URL); look("home")
        for mode in ("simo", "kami"):  # 100首すべてを、札と問題の両方で表示する
            pg.evaluate("""m => { mode = m; groups = [...Array(10).keys()]; start(); }""", mode)
            for i in range(100):
                pg.evaluate("i => { game.queue[0] = POEMS[i]; game.cards = Array.from({length: 6}, (_, k) => POEMS[(i + k) % 100]); draw(); }", i)
                assert pg.evaluate("[...document.querySelectorAll('.card')].every(c => /^[ぁ-ん]+$/.test(c.textContent))"), (name, mode, i)  # 取る札はひらがなだけ
                bad = pg.evaluate(FIT); assert not bad, (name, mode, bad)
                if i == 0: look(mode)
            pg.evaluate("show('home')")
        for i in range(100):  # 答えの表示
            pg.evaluate("i => answer(POEMS[i], true)", i); bad = pg.evaluate(FIT); assert not bad, (name, bad)
            assert pg.evaluate("document.documentElement.scrollHeight <= innerHeight && document.documentElement.scrollWidth <= innerWidth"), (name, i)
            if i == 75: look("answer")

        # ねずみは全部の動きが出て、同じ動きは続かない
        for ok, n in (("true", 4), ("false", 3)):
            seen = pg.evaluate("ok => Array.from({length: 80}, () => { answer(POEMS[0], ok); return $('act').className; })", ok == "true")
            assert len(set(seen)) == n and all(a != b for a, b in zip(seen, seen[1:])), seen

        # 範囲を選び、2首間違えて最後まで遊ぶ
        pg.reload(); pg.click('[data-g="0"]'); assert pg.is_disabled("#start")
        pg.click('[data-g="all"]'); assert "100首" in pg.inner_text("#start"); pg.click('[data-g="all"]')
        pg.click('[data-g="2"]'); pg.click('[data-m="kami"]'); pg.click("#start"); assert pg.inner_text("#count") == "1 / 10"
        pg.evaluate("() => { window.played = []; const org = play; play = ok => { played.push(ok); org(ok); }; }")
        missed = [tap(False)]; answer(False, missed[0]); look("wrong"); pg.click("#next")
        assert pg.evaluate("played") == [False]; pg.wait_for_function("audio.state === 'running'", timeout=5000); pg.click("#snd")  # 音を消す
        missed.append(tap(False)); answer(False, missed[1]); assert pg.evaluate("played.length") == 1; pg.click("#next"); pg.click("#snd")
        for i in range(8): assert pg.inner_text("#count") == f"{i + 3} / 10"; q = tap(True); assert 21 <= q <= 30; answer(True, q); pg.click("#next")
        assert pg.inner_text("#count") == "もう一度 あと2首"
        assert tap(True) == missed[0]; answer(True, missed[0]); pg.click("#next"); assert tap(True) == missed[1]; answer(True, missed[1]); assert pg.inner_text("#next") == "おわり"; pg.click("#next")
        assert "8首を1回で" in pg.inner_text("#score") and pg.locator("#list li").count() == 2; look("end")
        assert pg.evaluate("played.length") == 11
        pg.click("#again"); assert pg.inner_text("#count") == "1 / 10"
        # 答えの画面から戻る
        tap(True); assert pg.evaluate("appBack()") is True; assert pg.is_visible("#home") and pg.is_hidden("#answer")
        assert pg.evaluate("appBack()") is False
        assert not errs, (name, errs)
        print(name, "OK"); ctx.close()
    b.close()
