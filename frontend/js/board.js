let gameId = null;
let boardCards = [];
let selectedIndices = [];
let locked = false;
let foundSets = 0;
let deckLeft = 0;
let lastSetTrio = null;

function renderBoard(cards) {
  const board = document.getElementById('board');
  board.innerHTML = '';
  board.style.setProperty('--cols', Math.ceil(cards.length / 3));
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

function applyStats(state) {
  if (state.score !== undefined) {
    document.getElementById('score').textContent = state.score;
  }
  if (state.deck_left !== undefined) {
    deckLeft = state.deck_left;
    document.getElementById('deck-count').textContent = state.deck_left;
  }
  if (state.sets_on_board !== undefined) {
    document.getElementById('sets-on-board').textContent = state.sets_on_board;
  }
  updateAdd3Button();
}

function updateAdd3Button() {
  const addAmount = Math.min(3, deckLeft);
  document.getElementById('btn-add3').disabled =
    addAmount === 0 || boardCards.length + addAmount > 21;
}

async function syncState() {
  const state = await api.getState(gameId);
  boardCards = state.board;
  renderBoard(boardCards);
  applyStats(state);
  return state;
}

function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function startNewGame() {
  const data = await api.newGame();
  gameId = data.game_id;
  selectedIndices = [];
  foundSets = 0;
  locked = false;
  document.getElementById('found-sets').textContent = '0';
  setMessage('');
  clearLastSet();
  await syncState();
}

function toggleSelect(el) {
  if (locked || !gameId) return;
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

async function evaluateSelection() {
  locked = true;
  const els = selectedIndices.map(i => document.querySelector(`.card[data-index="${i}"]`));
  const trio = selectedIndices.map(i => boardCards[i]);
  const res = await api.checkSet(gameId, selectedIndices);
  els.forEach(el => el.classList.add(res.valid ? 'correct' : 'wrong'));
  setMessage(res.valid ? 'Это сет!' : 'Не сет', res.valid ? 'ok' : 'err');
  if (res.valid) {
    renderLastSet(trio);
    foundSets++;
    document.getElementById('found-sets').textContent = foundSets;
    await delay(650);
    const state = await syncState();
    selectedIndices = [];
    locked = false;
    if (state.game_over) endGame(state.score);
  } else {
    applyStats(res);
    await delay(650);
    els.forEach(el => el.classList.remove('wrong', 'selected'));
    selectedIndices = [];
    locked = false;
  }
}

async function addThree() {
  if (locked || !gameId) return;
  try {
    await api.add3(gameId);
    selectedIndices = [];
    await syncState();
    setMessage('');
  } catch {
    setMessage('Нельзя добавить карты', 'err');
  }
}

async function showHint() {
  if (locked || !gameId) return;
  const res = await api.hint(gameId);
  if (!res.indices) {
    setMessage('Сетов на поле нет — жми «Ещё 3 карты»');
    return;
  }
  res.indices.forEach(i => {
    document.querySelector(`.card[data-index="${i}"]`)?.classList.add('hint');
  });
  setTimeout(() => {
    document.querySelectorAll('.card.hint').forEach(el => el.classList.remove('hint'));
  }, 2000);
}

function renderLastSet(trio) {
  lastSetTrio = trio;
  document.querySelectorAll('.mini-card').forEach((slot, i) => {
    slot.innerHTML = '';
    if (!trio[i]) return;
    const card = renderCard(trio[i]);
    while (card.firstChild) slot.appendChild(card.firstChild);
  });
}

function clearLastSet() {
  lastSetTrio = null;
  document.querySelectorAll('.mini-card').forEach(slot => {
    slot.innerHTML = '';
  });
}

function repaintCards() {
  selectedIndices = [];
  renderBoard(boardCards);
  if (lastSetTrio) renderLastSet(lastSetTrio);
}

function endGame(score) {
  stopTimer();
  const name = prompt(`Игра окончена! Счёт: ${score}. Введите имя для таблицы рекордов:`);
  if (name) {
    api.postScore({ name, score, time: elapsedSeconds }).then(refreshLeaderboard);
  }
}

function initBoardInteractions() {
  document.getElementById('board').addEventListener('click', e => {
    const card = e.target.closest('.card');
    if (card) toggleSelect(card);
  });
}
