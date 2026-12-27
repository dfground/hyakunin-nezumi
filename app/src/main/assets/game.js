// 出題と採点。画面には触らない
const CARDS = 6;

function shuffle(a, rnd = Math.random) {
  a = a.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

/** groups: 選んだ組(0 = 1-10番)。queue の先頭が今の問題 */
function newGame(poems, groups, rnd = Math.random) {
  const range = poems.filter(p => groups.includes(Math.floor((p[0] - 1) / 10)));
  const g = { rnd, range, queue: shuffle(range, rnd), total: range.length, asked: 0, missed: [] };
  deal(g);
  return g;
}

/** 今の問題の札を並べる。外れの札は、選んだ範囲の別の歌から取る */
function deal(g) {
  const q = g.queue[0];
  if (q) g.cards = shuffle([q, ...shuffle(g.range.filter(p => p !== q), g.rnd).slice(0, CARDS - 1)], g.rnd);
}

/** 札を取る。間違えた歌は最後に回す */
function take(g, card) {
  const q = g.queue.shift(), ok = card === q;
  if (g.asked < g.total) g.asked++;
  if (!ok) {
    g.queue.push(q);
    if (!g.missed.includes(q)) g.missed.push(q);
  }
  deal(g);
  return ok;
}

if (typeof module !== 'undefined') module.exports = { CARDS, newGame, take };
