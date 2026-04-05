/* ─── State machine ──────────────────────────────────────────────────── */
const states = {
  idle:    document.getElementById('state-idle'),
  loading: document.getElementById('state-loading'),
  results: document.getElementById('state-results'),
};

function showState(name) {
  const prev = Object.entries(states).find(([, el]) => el.classList.contains('active'));

  // Exit the current state with a downward slide
  if (prev && prev[0] !== name) {
    const prevEl = prev[1];
    prevEl.classList.add('exit-down');
    setTimeout(() => {
      prevEl.classList.remove('active', 'exit-down');
    }, 420);
  }

  // Enter the new state
  const next = states[name];
  next.classList.add('active');
  next.scrollTop = 0;
}

/* ─── Loading teaser ─────────────────────────────────────────────────── */
function setLoadingTeaser(msg) {
  const el = document.getElementById('loading-teaser');
  if (!el) return;
  el.style.opacity = '0';
  setTimeout(() => {
    el.textContent = msg;
    el.style.opacity = '1';
  }, 200);
}

/* ─── Tone selector ──────────────────────────────────────────────────── */
let selectedTone = 'conversational';

document.querySelectorAll('.tone-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.tone-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    selectedTone = btn.dataset.tone;
  });
});

/* ─── Current result store ───────────────────────────────────────────── */
let currentResult = null;

/* ─── Helpers ────────────────────────────────────────────────────────── */
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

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

function confidenceClass(level) {
  const l = (level || '').toLowerCase();
  if (l === 'high') return 'confidence-high';
  if (l === 'low')  return 'confidence-low';
  return 'confidence-medium';
}

function confidenceLabel(level) {
  const l = (level || '').toLowerCase();
  if (l === 'high') return '● High';
  if (l === 'low')  return '○ Low';
  return '◐ Med';
}

function toneBadgeLabel(tone) {
  const labels = { academic: 'Academic', conversational: 'Conversational', dramatic: 'Dramatic', meme: '🫠 Meme' };
  return labels[tone] || tone;
}

/* ─── Header rendering ───────────────────────────────────────────────── */
function renderHeader(data) {
  document.getElementById('result-pivot').textContent  = data.pivot;
  document.getElementById('result-domain').textContent = data.domain;
  document.getElementById('result-era').textContent    = data.era;
  document.getElementById('result-tone').textContent   = toneBadgeLabel(data.tone || selectedTone);
}

/* ─── Timeline node builder ──────────────────────────────────────────── */
function buildTimelineNode(ripple, i) {
  const node = document.createElement('div');
  node.className = 'timeline-node';
  node.id = `tnode-${i}`;
  node.style.animationDelay = `${i * 0.08}s`;

  node.innerHTML = `
    <div class="timeline-year">${escapeHtml(String(ripple.year || ''))}</div>
    <div class="timeline-content">
      <div class="soe-lead" id="soe-lead-${i}"></div>
      <div class="node-context" id="node-context-${i}">
        <div class="node-headline">${escapeHtml(ripple.headline || '')}</div>
        <div class="node-body">
          <strong>Cause:</strong> ${escapeHtml(ripple.cause || '')}<br/>
          <strong>Consequence:</strong> ${escapeHtml(ripple.consequence || '')}
        </div>
      </div>
      <div class="node-footer" id="footer-${i}">
        <div class="node-footer-left">
          <span class="magnitude-badge ${magnitudeClass(ripple.magnitude)}">${escapeHtml(ripple.magnitude || 'medium')}</span>
          <span id="confidence-${i}"></span>
        </div>
        <div class="node-footer-right">
          <button class="go-deeper-btn" id="gd-btn-${i}" data-idx="${i}">
            <span class="go-deeper-arrow">&#8627;</span> Go deeper
          </button>
        </div>
      </div>
      <div class="branch-container" id="branch-${i}">
        <div class="branch-header">
          <span>&#8627; Branch: if <em id="branch-label-${i}"></em></span>
          <button class="branch-close" data-idx="${i}" title="Close branch">&#10005;</button>
        </div>
        <div class="branch-timeline" id="branch-timeline-${i}"></div>
      </div>
    </div>
  `;
  return node;
}

/* ─── Render initial ripple nodes (no badges/second-order yet) ───────── */
function renderRippleNodes(rippleChain) {
  const timeline = document.getElementById('timeline');
  timeline.innerHTML = '';
  rippleChain.forEach((ripple, i) => {
    const node = buildTimelineNode(ripple, i);
    timeline.appendChild(node);
  });

  // Wire go-deeper buttons
  timeline.querySelectorAll('.go-deeper-btn').forEach(btn => {
    btn.addEventListener('click', () => handleGoDeeper(parseInt(btn.dataset.idx)));
  });

  // Wire branch-close buttons
  timeline.querySelectorAll('.branch-close').forEach(btn => {
    btn.addEventListener('click', () => closeBranch(parseInt(btn.dataset.idx)));
  });
}

/* ─── Merge validation notes into existing nodes ─────────────────────── */
function mergeValidation(notes) {
  notes.forEach(note => {
    const i = note.ripple_index ?? note.ripple_index;
    const slot = document.getElementById(`confidence-${i}`);
    if (!slot) return;
    const cls = confidenceClass(note.confidence);
    slot.innerHTML = `
      <span class="confidence-badge ${cls}">
        ${confidenceLabel(note.confidence)}
        <span class="confidence-tooltip">Historical confidence: ${escapeHtml(note.note || '')}</span>
      </span>
    `;
  });
}

/* ─── Merge second-order effects into existing nodes ─────────────────── */
function mergeSecondOrder(effects) {
  effects.forEach((effect, i) => {
    const idx = effect.ripple_index ?? i;
    const leadSlot   = document.getElementById(`soe-lead-${idx}`);
    const contextEl  = document.getElementById(`node-context-${idx}`);
    if (!leadSlot) return;

    const effectText = escapeHtml(effect.effect || '');

    // Fill the pull-quote lead with the second-order effect
    leadSlot.innerHTML = `
      <div class="soe-pull-quote">${effectText}</div>
      <div class="soe-context-bridge">&#8593; This happened because&hellip;</div>
    `;

    // Demote headline/cause/consequence to supporting context
    if (contextEl) contextEl.classList.add('demoted');
  });
}

/* ─── Render verdict card ────────────────────────────────────────────── */
function renderVerdict(verdict, verdictScore) {
  const card    = document.getElementById('verdict-card');
  const bar     = document.getElementById('verdict-score-bar');
  const huge    = document.getElementById('verdict-score-huge');
  const textEl  = document.getElementById('verdict-text');
  const cls     = verdictClass(verdictScore);

  bar.className        = `verdict-score-bar ${cls}`;
  huge.textContent     = verdictLabel(verdictScore).toUpperCase();
  huge.className       = `verdict-score-huge ${cls}`;
  textEl.textContent   = verdict;
  card.style.display   = '';
}

/* ─── SSE stream handler ─────────────────────────────────────────────── */
function handleStreamEvent(data) {
  switch (data.type) {
    case 'analysis': {
      currentResult.domain = data.domain;
      currentResult.era    = data.era;
      const depCount = (data.key_dependencies || []).length;
      setLoadingTeaser(`Analyzing ${data.era}\u2026 found ${depCount} civilizational break${depCount !== 1 ? 's' : ''}`);
      break;
    }
    case 'ripples': {
      const n = (data.ripple_chain || []).length;
      setLoadingTeaser(`Tracing ${n} consequences across time\u2026`);
      currentResult.rippleChain = data.ripple_chain || [];
      renderHeader(currentResult);
      renderRippleNodes(currentResult.rippleChain);
      showState('results');
      break;
    }
    case 'validation': {
      currentResult.validationNotes = data.validation_notes || [];
      mergeValidation(currentResult.validationNotes);
      break;
    }
    case 'second_order': {
      currentResult.secondOrderEffects = data.second_order_effects || [];
      mergeSecondOrder(currentResult.secondOrderEffects);
      break;
    }
    case 'verdict': {
      currentResult.verdict      = data.verdict;
      currentResult.verdictScore = data.verdict_score;
      renderVerdict(data.verdict, data.verdict_score);
      break;
    }
    case 'done': {
      // Pipeline complete — nothing left to do
      break;
    }
    case 'error': {
      alert(`Pipeline error: ${data.message}`);
      showState('idle');
      break;
    }
  }
}

/* ─── Main send function ─────────────────────────────────────────────── */
async function sendRipple(pivot, tone) {
  // Reset state
  currentResult = { pivot, tone, domain: '', era: '', rippleChain: [], validationNotes: [], secondOrderEffects: [], verdict: '', verdictScore: '' };
  document.getElementById('timeline').innerHTML = '';
  document.getElementById('verdict-card').style.display = 'none';

  // Show pivot text in loading state
  const pivotDisplay = document.getElementById('loading-pivot-display');
  if (pivotDisplay) pivotDisplay.textContent = `"${pivot}"`;
  setLoadingTeaser('Sending the ripple\u2026');

  showState('loading');

  try {
    const response = await fetch('/api/ripple/stream', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ pivot, tone }),
    });

    if (!response.ok) {
      const err = await response.json().catch(() => ({ detail: response.statusText }));
      throw new Error(err.detail || `HTTP ${response.status}`);
    }

    const reader  = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      // Process all complete SSE lines in the buffer
      const lines = buffer.split('\n');
      buffer = lines.pop();  // keep any incomplete trailing line

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        try {
          const data = JSON.parse(line.slice(6));
          handleStreamEvent(data);
        } catch (e) {
          console.warn('SSE parse error:', e, line);
        }
      }
    }
  } catch (err) {
    alert(`Error: ${err.message}`);
    showState('idle');
  }
}

/* ─── Go Deeper ──────────────────────────────────────────────────────── */
let activeBranchIdx = null;

async function handleGoDeeper(idx) {
  const btn = document.getElementById(`gd-btn-${idx}`);
  const branchContainer = document.getElementById(`branch-${idx}`);
  const branchTimeline  = document.getElementById(`branch-timeline-${idx}`);
  const branchLabel     = document.getElementById(`branch-label-${idx}`);

  // Toggle: close if already open
  if (activeBranchIdx === idx && branchContainer.classList.contains('open')) {
    closeBranch(idx);
    return;
  }

  // Close any previously open branch
  if (activeBranchIdx !== null) {
    closeBranch(activeBranchIdx);
  }

  const ripple = currentResult.rippleChain[idx];
  if (!ripple) return;

  // Dim all nodes below this one
  activeBranchIdx = idx;
  applyBranchDimming(idx);

  // Open the container and show loading
  branchLabel.textContent = ripple.headline || ripple.consequence;
  branchContainer.classList.add('open');
  branchTimeline.innerHTML = `
    <div class="branch-loading">
      <span class="branch-spinner"></span>
      <span>Branching from this moment...</span>
    </div>
  `;
  btn.classList.add('open', 'loading');
  btn.querySelector('.go-deeper-arrow').innerHTML = '&#8627;';

  // Build a pivot from this ripple's consequence
  const branchPivot = `What if: ${ripple.consequence}`;

  try {
    const response = await fetch('/api/ripple/stream', {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify({ pivot: branchPivot, tone: currentResult.tone || 'conversational' }),
    });

    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    btn.classList.remove('loading');

    const reader  = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';
    let branchRipples = [];
    let firstRipples = true;

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });

      const lines = buffer.split('\n');
      buffer = lines.pop();

      for (const line of lines) {
        if (!line.startsWith('data: ')) continue;
        try {
          const data = JSON.parse(line.slice(6));

          if (data.type === 'ripples') {
            branchRipples = data.ripple_chain || [];
            if (firstRipples) {
              branchTimeline.innerHTML = '';
              firstRipples = false;
            }
            branchRipples.forEach((r, j) => {
              const node = document.createElement('div');
              node.className = 'branch-node';
              node.style.animationDelay = `${j * 0.07}s`;
              node.innerHTML = `
                <div class="branch-year">${escapeHtml(String(r.year || ''))}</div>
                <div class="branch-content">
                  <div class="branch-headline">${escapeHtml(r.headline || '')}</div>
                  <div class="branch-consequence">${escapeHtml(r.consequence || '')}</div>
                  <span class="branch-magnitude ${magnitudeClass(r.magnitude)}">${escapeHtml(r.magnitude || 'medium')}</span>
                </div>
              `;
              branchTimeline.appendChild(node);
            });
          } else if (data.type === 'verdict') {
            const verdictEl = document.createElement('div');
            verdictEl.className = 'branch-verdict';
            verdictEl.innerHTML = `
              <span class="branch-verdict-label">Branch verdict</span>
              ${escapeHtml(data.verdict || '')}
            `;
            branchTimeline.appendChild(verdictEl);
          } else if (data.type === 'error') {
            branchTimeline.innerHTML = `<div class="branch-loading" style="color:var(--red)">Error: ${escapeHtml(data.message)}</div>`;
          }
        } catch (e) {
          console.warn('Branch SSE parse error:', e);
        }
      }
    }
  } catch (err) {
    branchTimeline.innerHTML = `<div class="branch-loading" style="color:var(--red)">Failed: ${escapeHtml(err.message)}</div>`;
    btn.classList.remove('loading');
  }
}

function closeBranch(idx) {
  const container = document.getElementById(`branch-${idx}`);
  const btn       = document.getElementById(`gd-btn-${idx}`);
  if (container) container.classList.remove('open');
  if (btn)       btn.classList.remove('open', 'loading');
  removeBranchDimming();
  activeBranchIdx = null;
}

function applyBranchDimming(branchIdx) {
  document.querySelectorAll('.timeline-node').forEach(node => {
    const id = node.id;  // e.g. "tnode-3"
    const nodeIdx = parseInt(id.replace('tnode-', ''), 10);
    if (nodeIdx > branchIdx) {
      node.classList.add('dimmed');
    } else {
      node.classList.remove('dimmed');
    }
  });
}

function removeBranchDimming() {
  document.querySelectorAll('.timeline-node').forEach(node => {
    node.classList.remove('dimmed');
  });
}

/* ─── Share URL ──────────────────────────────────────────────────────── */
async function shareResult() {
  if (!currentResult) return;

  const payload = JSON.stringify({
    pivot:       currentResult.pivot,
    tone:        currentResult.tone,
    domain:      currentResult.domain,
    era:         currentResult.era,
    rippleChain: currentResult.rippleChain,
    validationNotes:     currentResult.validationNotes,
    secondOrderEffects:  currentResult.secondOrderEffects,
    verdict:      currentResult.verdict,
    verdictScore: currentResult.verdictScore,
  });

  let encoded;
  try {
    // Try native compression (CompressionStream — available in modern browsers)
    const stream = new CompressionStream('deflate-raw');
    const writer = stream.writable.getWriter();
    const reader = stream.readable.getReader();
    writer.write(new TextEncoder().encode(payload));
    writer.close();

    const chunks = [];
    let done = false;
    while (!done) {
      const { value, done: d } = await reader.read();
      done = d;
      if (value) chunks.push(value);
    }
    const compressed = new Uint8Array(chunks.reduce((acc, c) => acc + c.length, 0));
    let offset = 0;
    for (const chunk of chunks) {
      compressed.set(chunk, offset);
      offset += chunk.length;
    }
    encoded = btoa(String.fromCharCode(...compressed));
  } catch {
    // Fallback: plain base64 (no compression)
    encoded = btoa(Array.from(new TextEncoder().encode(payload), b => String.fromCharCode(b)).join(''));
  }

  const url = `${location.origin}${location.pathname}?d=${encodeURIComponent(encoded)}`;

  try {
    await navigator.clipboard.writeText(url);
    flashButton('share-btn', 'Copied!');
  } catch {
    prompt('Copy this link:', url);
  }
}

/* ─── Copy as text ───────────────────────────────────────────────────── */
async function copyAsText() {
  if (!currentResult) return;

  const lines = [
    `BUTTERFLY EFFECT: ${currentResult.pivot}`,
    `Domain: ${currentResult.domain} | Era: ${currentResult.era} | Tone: ${currentResult.tone}`,
    '',
  ];

  currentResult.rippleChain.forEach((r, i) => {
    const validation = currentResult.validationNotes[i];
    const second     = currentResult.secondOrderEffects[i];
    lines.push(`${i + 1}. [${r.year}] ${r.headline} (${r.magnitude})${validation ? ` [${validation.confidence} confidence]` : ''}`);
    lines.push(`   Cause: ${r.cause}`);
    lines.push(`   → ${r.consequence}`);
    if (second) lines.push(`   ~ ${second.effect}`);
    lines.push('');
  });

  if (currentResult.verdict) {
    lines.push(`VERDICT (${(currentResult.verdictScore || '').toUpperCase()}): ${currentResult.verdict}`);
  }

  try {
    await navigator.clipboard.writeText(lines.join('\n'));
    flashButton('copy-text-btn', '✓ Copied');
  } catch {
    prompt('Copy this text:', lines.join('\n'));
  }
}

function flashButton(id, label) {
  const btn = document.getElementById(id);
  if (!btn) return;
  const original = btn.innerHTML;
  btn.classList.add('copied');
  btn.textContent = label;
  setTimeout(() => {
    btn.innerHTML = original;
    btn.classList.remove('copied');
  }, 2000);
}

/* ─── Restore from share URL on load ────────────────────────────────── */
async function maybeRestoreFromUrl() {
  const params = new URLSearchParams(location.search);
  const encoded = params.get('d');
  if (!encoded) return;

  try {
    let payload;
    try {
      // Try decompress
      const compressed = Uint8Array.from(atob(decodeURIComponent(encoded)), c => c.charCodeAt(0));
      const stream = new DecompressionStream('deflate-raw');
      const writer = stream.writable.getWriter();
      const reader = stream.readable.getReader();
      writer.write(compressed);
      writer.close();

      const chunks = [];
      let done = false;
      while (!done) {
        const { value, done: d } = await reader.read();
        done = d;
        if (value) chunks.push(value);
      }
      payload = new TextDecoder().decode(new Uint8Array(chunks.reduce((a, c) => a + c.length, 0)));
      let offset = 0;
      const merged = new Uint8Array(chunks.reduce((a, c) => a + c.length, 0));
      for (const c of chunks) { merged.set(c, offset); offset += c.length; }
      payload = new TextDecoder().decode(merged);
    } catch {
      // Fallback: plain base64
      payload = new TextDecoder().decode(Uint8Array.from(atob(decodeURIComponent(encoded)), c => c.charCodeAt(0)));
    }

    const data = JSON.parse(payload);
    currentResult = {
      pivot:               data.pivot,
      tone:                data.tone || 'conversational',
      domain:              data.domain,
      era:                 data.era,
      rippleChain:         data.rippleChain || [],
      validationNotes:     data.validationNotes || [],
      secondOrderEffects:  data.secondOrderEffects || [],
      verdict:             data.verdict,
      verdictScore:        data.verdictScore,
    };

    renderHeader(currentResult);
    renderRippleNodes(currentResult.rippleChain);
    showState('results');
    if (currentResult.validationNotes.length) mergeValidation(currentResult.validationNotes);
    if (currentResult.secondOrderEffects.length) mergeSecondOrder(currentResult.secondOrderEffects);
    if (currentResult.verdict) renderVerdict(currentResult.verdict, currentResult.verdictScore);

    // Clean up URL without reloading
    history.replaceState(null, '', location.pathname);
  } catch (e) {
    console.warn('Failed to restore from share URL:', e);
  }
}

/* ─── Event wiring ───────────────────────────────────────────────────── */
document.getElementById('submit-btn').addEventListener('click', () => {
  const pivot = document.getElementById('pivot-input').value.trim();
  if (!pivot) return;
  sendRipple(pivot, selectedTone);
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
  if (activeBranchIdx !== null) closeBranch(activeBranchIdx);
  // Clear the input so it feels fresh, not like going 'back'
  document.getElementById('pivot-input').value = '';
  showState('idle');
  // Focus the textarea after transition
  setTimeout(() => document.getElementById('pivot-input').focus(), 550);
});

document.getElementById('share-btn').addEventListener('click', shareResult);
document.getElementById('copy-text-btn').addEventListener('click', copyAsText);

/* ─── Init ───────────────────────────────────────────────────────────── */
maybeRestoreFromUrl();