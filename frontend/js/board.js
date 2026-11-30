const MOCK_BOARD = [
  { color: 0, shape: 0, count: 2, fill: 2 },
  { color: 1, shape: 1, count: 0, fill: 0 },
  { color: 2, shape: 2, count: 1, fill: 1 },
  { color: 0, shape: 1, count: 1, fill: 1 },
  { color: 1, shape: 2, count: 2, fill: 0 },
  { color: 2, shape: 0, count: 0, fill: 2 },
  { color: 0, shape: 2, count: 0, fill: 1 },
  { color: 1, shape: 0, count: 2, fill: 1 },
  { color: 2, shape: 1, count: 2, fill: 2 },
  { color: 0, shape: 0, count: 1, fill: 0 },
  { color: 1, shape: 1, count: 2, fill: 2 },
  { color: 2, shape: 2, count: 0, fill: 0 },
];

let boardCards = [...MOCK_BOARD];
let selectedIndices = [];
let locked = false;

function renderBoard(cards) {
  const board = document.getElementById('board');
  board.innerHTML = '';
  cards.forEach((card, i) => {
    const el = renderCard(card);
    el.dataset.index = i;
    board.appendChild(el);
  });
}

function setMessage(text, cls = '') {
  const msg = document.getElementById('message');
  msg.textContent = text;
  msg.className = `message ${cls}`;
}

function updateStats() {
  document.getElementById('sets-on-board').textContent = countSets(boardCards);
}

function isSet3(a, b, c) {
  return ['color', 'shape', 'count', 'fill'].every(k => (a[k] + b[k] + c[k]) % 3 === 0);
}

function countSets(cards) {
  let n = 0;
  for (let i = 0; i < cards.length; i++) {
    for (let j = i + 1; j < cards.length; j++) {
      for (let k = j + 1; k < cards.length; k++) {
        if (isSet3(cards[i], cards[j], cards[k])) n++;
      }
    }
  }
  return n;
}

function toggleSelect(el) {
  if (locked) return;
  const idx = Number(el.dataset.index);
  if (el.classList.contains('selected')) {
    el.classList.remove('selected');
    selectedIndices = selectedIndices.filter(i => i !== idx);
    return;
  }
  if (selectedIndices.length >= 3) return;
  el.classList.add('selected');
  selectedIndices.push(idx);
  if (selectedIndices.length === 3) evaluateSelection();
}

function evaluateSelection() {
  locked = true;
  const els = selectedIndices.map(i => document.querySelector(`.card[data-index="${i}"]`));
  const [a, b, c] = selectedIndices.map(i => boardCards[i]);
  const win = isSet3(a, b, c);
  els.forEach(el => el.classList.add(win ? 'correct' : 'wrong'));
  setMessage(win ? 'Это сет!' : 'Не сет', win ? 'ok' : 'err');
  setTimeout(() => {
    if (win) {
      const score = document.getElementById('score');
      const found = document.getElementById('found-sets');
      score.textContent = Number(score.textContent) + 3;
      found.textContent = Number(found.textContent) + 1;
      boardCards = boardCards.filter((_, i) => !selectedIndices.includes(i));
      renderBoard(boardCards);
    } else {
      els.forEach(el => el.classList.remove('wrong', 'selected'));
    }
    selectedIndices = [];
    locked = false;
    updateStats();
  }, 650);
}

function initBoardInteractions() {
  document.getElementById('board').addEventListener('click', e => {
    const card = e.target.closest('.card');
    if (card) toggleSelect(card);
  });
}

function newGame() {
  boardCards = [...MOCK_BOARD];
  selectedIndices = [];
  locked = false;
  renderBoard(boardCards);
  document.getElementById('score').textContent = '0';
  document.getElementById('found-sets').textContent = '0';
  setMessage('');
  updateStats();
}
