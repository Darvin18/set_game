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

function renderBoard(cards) {
  const board = document.getElementById('board');
  board.innerHTML = '';
  cards.forEach((card, i) => {
    const el = renderCard(card);
    el.dataset.index = i;
    board.appendChild(el);
  });
}
