/* ─── State machine ──────────────────────────────────────────────── */
const states = {
  idle:    document.getElementById('state-idle'),
  loading: document.getElementById('state-loading'),
  results: document.getElementById('state-results'),
};

function showState(name) {
  Object.values(states).forEach(el => el.classList.remove('active'));
  states[name].classList.add('active');
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

/* ─── Loading status rotation ────────────────────────────────────── */
const statusMessages = [
  'Analyzing the pivot...',
  'Mapping the causal chain...',
  'Finding second-order effects...',
  'Rendering the verdict...',
];

let statusInterval = null;

function startLoadingMessages() {
  const el = document.getElementById('loading-status');
  let idx = 0;
  el.textContent = statusMessages[0];
  statusInterval = setInterval(() => {
    idx = (idx + 1) % statusMessages.length;
    el.style.opacity = '0';
    setTimeout(() => {
      el.textContent = statusMessages[idx];
      el.style.opacity = '1';
    }, 300);
  }, 2200);
}

function stopLoadingMessages() {
  clearInterval(statusInterval);
}

/* ─── Timeline rendering ─────────────────────────────────────────── */
function magnitudeClass(mag) {
  const m = (mag || '').toLowerCase();
  if (m === 'high') return 'magnitude-high';
  if (m === 'low')  return 'magnitude-low';
  return 'magnitude-medium';
}

function verdictClass(score) {
  const s = (score || '').toLowerCase();
  if (s === 'positive') return 'verdict-positive';
  if (s === 'negative') return 'verdict-negative';
  return 'verdict-chaotic';
}

function verdictLabel(score) {
  const s = (score || '').toLowerCase();
  if (s === 'positive') return 'Net Positive';
  if (s === 'negative') return 'Net Negative';
  return 'Pure Chaos';
}

function renderTimeline(data) {
  // Header
  document.getElementById('result-pivot').textContent  = data.pivot;
  document.getElementById('result-domain').textContent = data.domain;
  document.getElementById('result-era').textContent    = data.era;

  // Timeline nodes
  const timeline = document.getElementById('timeline');
  timeline.innerHTML = '';

  data.ripples.forEach((ripple, i) => {
    const node = document.createElement('div');
    node.className = 'timeline-node';
    node.style.animationDelay = `${i * 0.1}s`;

    const secondOrderHtml = ripple.second_order
      ? `<div class="node-footer">
           <span class="magnitude-badge ${magnitudeClass(ripple.magnitude)}">${ripple.magnitude || 'medium'}</span>
           <button class="second-order-toggle" data-idx="${i}">
             <span class="toggle-icon">&#9654;</span> Unexpected effect
           </button>
         </div>
         <div class="second-order-content" id="second-order-${i}">
           <span class="second-order-label">Second-order effect</span>
           ${escapeHtml(ripple.second_order)}
         </div>`
      : `<div class="node-footer">
           <span class="magnitude-badge ${magnitudeClass(ripple.magnitude)}">${ripple.magnitude || 'medium'}</span>
         </div>`;

    node.innerHTML = `
      <div class="timeline-year">${escapeHtml(ripple.year)}</div>
      <div class="timeline-content">
        <div class="node-headline">${escapeHtml(ripple.headline)}</div>
        <div class="node-body">
          <strong>Cause:</strong> ${escapeHtml(ripple.cause)}<br/>
          <strong>Consequence:</strong> ${escapeHtml(ripple.consequence)}
        </div>
        ${secondOrderHtml}
      </div>
    `;
    timeline.appendChild(node);
  });

  // Verdict
  const scoreClass = verdictClass(data.verdict_score);
  const badge = document.getElementById('verdict-score-badge');
  badge.textContent  = verdictLabel(data.verdict_score);
  badge.className    = `verdict-badge ${scoreClass}`;
  document.getElementById('verdict-text').textContent = data.verdict;

  // Wire up second-order toggles
  timeline.querySelectorAll('.second-order-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const idx     = btn.dataset.idx;
      const content = document.getElementById(`second-order-${idx}`);
      const isOpen  = content.classList.contains('open');
      content.classList.toggle('open', !isOpen);
      btn.classList.toggle('open', !isOpen);
    });
  });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

/* ─── API call ───────────────────────────────────────────────────── */
async function sendRipple(pivot) {
  showState('loading');
  startLoadingMessages();

  try {
    const res = await fetch('/api/ripple', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ pivot }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: res.statusText }));
      throw new Error(err.detail || 'Something went wrong');
    }

    const data = await res.json();
    stopLoadingMessages();
    renderTimeline(data);
    showState('results');
  } catch (err) {
    stopLoadingMessages();
    alert(`Error: ${err.message}`);
    showState('idle');
  }
}

/* ─── Event wiring ───────────────────────────────────────────────── */
document.getElementById('submit-btn').addEventListener('click', () => {
  const pivot = document.getElementById('pivot-input').value.trim();
  if (!pivot) return;
  sendRipple(pivot);
});

document.getElementById('pivot-input').addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    document.getElementById('submit-btn').click();
  }
});

document.querySelectorAll('.chip').forEach(chip => {
  chip.addEventListener('click', () => {
    document.getElementById('pivot-input').value = chip.dataset.prompt;
    document.getElementById('pivot-input').focus();
  });
});

document.getElementById('start-over-btn').addEventListener('click', () => {
  showState('idle');
});
