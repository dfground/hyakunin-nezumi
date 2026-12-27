const assert = require('assert');
const { POEMS } = require('../app/src/main/assets/poems.js');
const { CARDS, newGame, take } = require('../app/src/main/assets/game.js');

// 歌のデータ ---
const kana = s => s.replace(/\{[^|{}]+\|([^|{}]+)\}/g, '$1');
assert.deepStrictEqual(POEMS.map(p => p[0]), Array.from({ length: 100 }, (_, i) => i + 1));
for (const [n, ku, yomi, name, nameYomi] of POEMS) {
  assert.strictEqual(ku.length, 5, n);
  ku.forEach((k, i) => {
    assert.match(kana(k), /^[ぁ-ん]+$/, `${n}: ふりがなのない字がある ${k}`);
    assert.doesNotMatch(k.replace(/\{[^}]+\}/g, ''), /[一-龥々]/, `${n}: ${k}`);
    const want = [5, 7, 5, 7, 7][i], len = kana(k).length;
    assert.ok(len >= want && len <= want + 1, `${n}: 音の数 ${kana(k)}`); // 字余りは1音まで
  });
  const y = yomi.split(' ');
  assert.strictEqual(y.length, 5, n);
  assert.match(y.join(''), /^[ぁ-ん]+$/);
  assert.doesNotMatch(yomi.replace("ちぢに", ""), /[ゐゑぢ]|てふ|[あいうえおかきくけこさしすせそたちつてとなにぬねのまみむめもやゆよらりるれろわ]ふ(?= |$)/, `${n}: ${yomi}`);
  y.forEach((s, i) => assert.ok(Math.abs(s.length - kana(ku[i]).length) <= 1, `${n}: ${s}`));
  assert.ok(name && /^[ぁ-ん]+$/.test(nameYomi), n);
}
for (const part of [[0, 3], [3, 5]]) assert.strictEqual(new Set(POEMS.map(p => kana(p[1].slice(...part).join('')))).size, 100);

// 解説 ---
const { NOTES } = require('../app/src/main/assets/notes.js');
assert.strictEqual(new Set(NOTES).size, 100);
for (const t of NOTES) {
  assert.doesNotMatch(t.replace(/\{[一-龥]+\|[ぁ-ん]+\}/g, ''), /[一-龥々{}|]/, t); // 漢字には必ずふりがな
  assert.ok(t.replace(/\{([^|]+)\|[^}]+\}/g, '$1').length <= 64, t);
}

// 出題と採点 ---
for (const groups of [[0], [9], [2, 5], [...Array(10).keys()]]) {
  const g = newGame(POEMS, groups), seen = [];
  assert.strictEqual(g.total, groups.length * 10);
  const wrongOnce = new Set(g.queue.slice(0, 3)), last = g.queue.at(-1);
  while (g.queue.length) {
    const q = g.queue[0];
    assert.strictEqual(new Set(g.cards).size, CARDS);
    assert.ok(g.cards.includes(q) && g.cards.every(c => groups.includes(Math.floor((c[0] - 1) / 10))));
    const miss = wrongOnce.delete(q);
    seen.push(q);
    assert.strictEqual(take(g, miss ? g.cards.find(c => c !== q) : q), !miss);
  }
  assert.strictEqual(seen.length, g.total + 3); // 全部1度ずつ + 間違えた3首
  assert.strictEqual(new Set(seen.slice(0, g.total)).size, g.total);
  assert.deepStrictEqual(seen.slice(g.total), g.missed);
  assert.strictEqual(g.missed.length, 3);
  assert.ok(seen.includes(last));
}
console.log('OK');
