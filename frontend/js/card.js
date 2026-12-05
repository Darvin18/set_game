const SVG_NS = 'http://www.w3.org/2000/svg';

const DEFAULT_CARD_COLORS = ['#d42a1e', '#2e8b2e', '#5c4fb0'];
const CARD_COLORS = loadCardColors();

function loadCardColors() {
  try {
    const saved = JSON.parse(localStorage.getItem('card-colors'));
    if (Array.isArray(saved) && saved.length === 3 && saved.every(c => /^#[0-9a-f]{6}$/i.test(c))) {
      return saved.slice();
    }
  } catch {}
  return DEFAULT_CARD_COLORS.slice();
}

function setCardColor(idx, hex) {
  CARD_COLORS[idx] = hex;
  const line = document.querySelector(`#hatch-${idx} line`);
  if (line) line.setAttribute('stroke', hex);
  localStorage.setItem('card-colors', JSON.stringify(CARD_COLORS));
}

function resetCardColors() {
  DEFAULT_CARD_COLORS.forEach((c, i) => setCardColor(i, c));
}

const SHAPES = [
  {
    viewBox: '0 6 50 24',
    build: () => {
      const el = document.createElementNS(SVG_NS, 'polygon');
      el.setAttribute('points', '25,8 48,18 25,28 2,18');
      return el;
    },
  },
  {
    viewBox: '2 7 46 22',
    build: () => {
      const el = document.createElementNS(SVG_NS, 'rect');
      el.setAttribute('x', '4');
      el.setAttribute('y', '9');
      el.setAttribute('width', '42');
      el.setAttribute('height', '18');
      el.setAttribute('rx', '9');
      return el;
    },
  },
  {
    viewBox: '0 2 50 34',
    stroked: true,
    build: () => {
      const el = document.createElementNS(SVG_NS, 'path');
      el.setAttribute('d', 'M9,26 C9,15 13,9 20,9 C27,9 29,23 35,25 C39,26 43,20 43,14');
      return el;
    },
  },
];

function svgEl(tag) {
  return document.createElementNS(SVG_NS, tag);
}

function ensureCardDefs() {
  if (document.getElementById('card-defs')) return;
  const svg = svgEl('svg');
  svg.id = 'card-defs';
  svg.setAttribute('width', '0');
  svg.setAttribute('height', '0');
  svg.style.position = 'absolute';
  const defs = svgEl('defs');
  CARD_COLORS.forEach((color, i) => {
    const pattern = svgEl('pattern');
    pattern.setAttribute('id', `hatch-${i}`);
    pattern.setAttribute('width', '4');
    pattern.setAttribute('height', '4');
    pattern.setAttribute('patternUnits', 'userSpaceOnUse');
    const line = svgEl('line');
    line.setAttribute('x1', '1');
    line.setAttribute('y1', '0');
    line.setAttribute('x2', '1');
    line.setAttribute('y2', '4');
    line.setAttribute('stroke', color);
    line.setAttribute('stroke-width', '1.4');
    pattern.appendChild(line);
    defs.appendChild(pattern);
  });
  const grad = svgEl('linearGradient');
  grad.setAttribute('id', 'card-grad');
  grad.setAttribute('x1', '0');
  grad.setAttribute('y1', '0');
  grad.setAttribute('x2', '0');
  grad.setAttribute('y2', '1');
  const s0 = svgEl('stop');
  s0.setAttribute('offset', '0');
  s0.setAttribute('stop-color', '#ffffff');
  const s1 = svgEl('stop');
  s1.setAttribute('offset', '1');
  s1.setAttribute('stop-color', '#eef0f8');
  grad.appendChild(s0);
  grad.appendChild(s1);
  defs.appendChild(grad);
  svg.appendChild(defs);
  document.body.appendChild(svg);
}

function renderSymbol(shape, colorIdx, fill) {
  const def = SHAPES[shape];
  const svg = svgEl('svg');
  svg.setAttribute('viewBox', def.viewBox);
  const color = CARD_COLORS[colorIdx];
  if (def.stroked) {
    const outer = def.build();
    outer.setAttribute('fill', 'none');
    outer.setAttribute('stroke', color);
    outer.setAttribute('stroke-width', '13');
    outer.setAttribute('stroke-linecap', 'round');
    svg.appendChild(outer);
    if (fill !== 2) {
      const inner = def.build();
      inner.setAttribute('fill', 'none');
      inner.setAttribute('stroke', 'url(#card-grad)');
      inner.setAttribute('stroke-width', '8');
      inner.setAttribute('stroke-linecap', 'round');
      svg.appendChild(inner);
      if (fill === 1) {
        // The light interior shows through the gaps in the hatch.
        const hatch = inner.cloneNode();
        hatch.setAttribute('stroke', `url(#hatch-${colorIdx})`);
        svg.appendChild(hatch);
      }
    }
    return svg;
  }
  const el = def.build();
  el.setAttribute('stroke', color);
  el.setAttribute('stroke-width', '2');
  if (fill === 2) {
    el.setAttribute('fill', color);
  } else if (fill === 1) {
    el.setAttribute('fill', `url(#hatch-${colorIdx})`);
  } else {
    el.setAttribute('fill', 'none');
  }
  svg.appendChild(el);
  return svg;
}

function renderCard(card) {
  ensureCardDefs();
  const el = document.createElement('div');
  el.className = 'card';
  for (let i = 0; i <= card.count; i++) {
    el.appendChild(renderSymbol(card.shape, card.color, card.fill));
  }
  return el;
}
