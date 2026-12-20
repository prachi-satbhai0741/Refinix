/* Refinix application UI.
 *
 * Every value rendered here comes from the coordinator. Nothing is defaulted to
 * a healthy-looking state: a missing observation renders as `unavailable`, which
 * the stylesheet hatches so it can never be mistaken for a measurement.
 *
 * Two rules this file is responsible for keeping:
 *   - ordinary product messages say what the person can do next, in their
 *     words. Internal chunk numbers and implementation jargon live behind
 *     Details and Advanced, not in the sentence a user reads;
 *   - a capability that does not exist is never implied. An attached file is
 *     described as received, never as read.
 */
'use strict';

import { renderMarkdown } from '/markdown.js';

const $ = (id) => document.getElementById(id);
const api = (p, o) => fetch(p, o).then(async (r) => {
  const body = await r.json().catch(() => ({}));
  if (!r.ok) {
    const error = new Error(body.error || 'HTTP ' + r.status);
    error.response = body;
    throw error;
  }
  return body;
});

/* A stroked 16x16 glyph. Geometry only — weight, size and colour are the
 * stylesheet's, so an icon inherits whatever control it is dropped into. */
function svgIcon(d) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 16 16');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  path.setAttribute('d', d);
  svg.append(path);
  return svg;
}

/* Two sheets, the back one drawn open so the front can overlap it without
 * needing a fill to hide behind — the control sits on glass, which has no
 * one colour to fill with. */
const ICON_COPY = 'M2.25 7.85a1.6 1.6 0 0 1 1.6-1.6h4.3a1.6 1.6 0 0 1 1.6 1.6v4.3'
  + 'a1.6 1.6 0 0 1-1.6 1.6h-4.3a1.6 1.6 0 0 1-1.6-1.6z'
  + 'M6.25 6.25V3.85a1.6 1.6 0 0 1 1.6-1.6h4.3a1.6 1.6 0 0 1 1.6 1.6v4.3'
  + 'a1.6 1.6 0 0 1-1.6 1.6h-2.4';
const ICON_TICK = 'M3.5 8.4 6.4 11.3 12.5 5.2';

/* An unavailable fact is rendered, never omitted and never filled in. */
function cell(value, note) {
  const dd = document.createElement('dd');
  if (value === null || value === undefined || value === '') {
    dd.className = 'unavailable';
    dd.textContent = note || 'unavailable';
  } else {
    dd.textContent = String(value);
  }
  return dd;
}

function kv(target, rows) {
  target.replaceChildren();
  for (const [key, value, note] of rows) {
    const div = document.createElement('div');
    const dt = document.createElement('dt');
    dt.textContent = key;
    div.append(dt, cell(value, note));
    target.append(div);
  }
}


/* ---- scroll, notices ------------------------------------------------- */

const NEAR_BOTTOM = 80;

function atBottom() {
  const t = $('thread');
  if (!t) return true;
  return t.scrollHeight - t.scrollTop - t.clientHeight < NEAR_BOTTOM;
}

let following = true;

/* Only pull the view down if the reader was already at the bottom. Scrolling
 * up to re-read must not be yanked away mid-answer. */
function maybeFollow() {
  const t = $('thread');
  if (!t) return;
  if (following) t.scrollTop = t.scrollHeight;
  const jump = $('jump-latest');
  if (jump) jump.hidden = following;
}

/* Recoverable problems are application notices, never words put in the
 * model's mouth. */
function notice(text, kind = 'error', why) {
  const host = $('notices');
  if (!host) return;
  const el = document.createElement('div');
  el.className = 'app-notice';
  el.dataset.kind = kind;
  el.append(text);
  if (why) {
    const span = document.createElement('span');
    span.className = 'why';
    span.textContent = why;
    el.append(span);
  }
  host.replaceChildren(el);
  setTimeout(() => { if (el.isConnected) el.remove(); }, 12000);
}

/* The context selection that actually ran, shown beside its reply. */
function contextNotice(selection) {
  if (!selection || !selection.omitted_count) return;
  const el = document.createElement('details');
  el.className = 'context-notice';
  const sum = document.createElement('summary');
  sum.textContent = selection.note
    || `${selection.omitted_count} earlier messages were left out of this reply.`;
  const dl = document.createElement('dl');
  const rows = [
    ['Left out of this request', `${selection.omitted_count} message(s) — still saved in this chat`],
    ['Sent to the model', `${selection.included_ids.length} message(s)`],
    ['Estimated size', `${selection.estimated_input_tokens} of ${selection.input_budget_tokens} tokens`],
    ['Context window', `${selection.context_window} tokens`],
    ['Reply allowance', `${selection.output_allowance} tokens`],
    ['How size was counted', selection.counting_method],
  ];
  for (const [k, v] of rows) {
    const dt = document.createElement('dt'); dt.textContent = k;
    const dd = document.createElement('dd'); dd.textContent = v;
    dl.append(dt, dd);
  }
  el.append(sum, dl);
  $('thread').append(el);
  maybeFollow();
}

/* ---------------------------------------------------------------- Chat --- */

const JOB_STEPS = ['created', 'context_preparing', 'queued', 'routing',
                   'running', 'validating', 'completed'];

let chatId = null;
let activeJob = null;
let jobState = null;
let lastSequence = 0;
let pendingEvents = new Map();
let replaying = null;

async function replayEvents() {
  const id = activeJob;
  if (!id || replaying === id) return;
  replaying = id;
  try {
    const detail = await api(`/v1/job?job_id=${id}`);
    if (activeJob === id) {
      connectionLost = false;
      for (const ev of detail.events) onEvent(ev);
      setJobChip(jobState);
    }
  } catch (e) { console.error('event replay unavailable:', e.message); }
  finally { if (replaying === id) replaying = null; }
}

function renderLife(current) {
  const list = $('life');
  if (!list) return;
  const at = JOB_STEPS.indexOf(current);
  list.replaceChildren();
  JOB_STEPS.forEach((step, i) => {
    const li = document.createElement('li');
    li.className = at < 0 ? 'st-todo'
      : i < at ? 'st-done' : i === at ? 'st-now' : 'st-todo';
    const dot = document.createElement('span');
    dot.className = 'dot';
    li.append(dot, document.createTextNode(step.replace(/_/g, ' ')));
    list.append(li);
  });
}

/* Render one turn into `host`, which defaults to the live thread.
 *
 * The detached-host argument is what makes the repair possible: openChat()
 * builds the whole replacement view off-screen and commits it in one step, so
 * a failure part-way through can never leave a cleared pane behind. */
function turn(role, text, attachments, plain, host, skill, artifacts) {
  const article = document.createElement('article');
  article.className = `turn turn-${role === 'user' ? 'user' : 'agent'}`;
  const box = document.createElement('div');
  box.className = role === 'user' ? 'bubble' : 'prose';
  if (role === 'user') {
    box.textContent = text;
  } else {
    box.dataset.raw = text;          // literal source, used for copy and re-render
    // One formatter defect must cost one message's formatting, not the
    // conversation. The fallback is textContent — never innerHTML.
    try {
      renderMarkdown(box, text);
    } catch (err) {
      box.replaceChildren();
      box.textContent = text;
      const note = document.createElement('p');
      note.className = 'lbl format-fallback';
      note.textContent = 'Formatting unavailable — shown as plain text';
      box.append(note);
      console.error('markdown render failed for one message:', err.message);
    }
  }
  article.append(box);
  if (attachments && attachments.length) {
    const list = document.createElement('ul');
    list.className = 'turn-attachments';
    list.setAttribute('aria-label', 'Files sent with this request');
    for (const record of attachments) list.append(attachmentRow(record, null));
    article.append(list);
    const note = document.createElement('p');
    note.className = 'lbl';
    note.textContent = 'Attached to this request. '
      + (attachments.some(record => record.reused) ? 'Earlier files were explicitly selected.' : '');
    article.append(note);
  }
  if (role === 'assistant' && artifacts && artifacts.length) {
    const list = document.createElement('ul');
    list.className = 'turn-attachments';
    list.setAttribute('aria-label', 'Documents Refinix produced');
    for (const artifact of artifacts) list.append(artifactRow(artifact));
    article.append(list);
  }
  if (role !== 'user' && !plain) {
    const bar = document.createElement('div');
    bar.className = 'turn-meta';
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.className = 'turn-copy';
    /* Icon-only now, so everything the label used to say has to go somewhere
     * a label is not: the glyph becomes a tick, the accessible name and the
     * tooltip both change, and only a failure spends colour. */
    const setCopyState = (state) => {
      const label = state === 'copied' ? 'Copied'
        : state === 'failed' ? 'Copy failed' : 'Copy reply';
      copy.dataset.copy = state;
      copy.title = label;
      copy.setAttribute('aria-label', label);
      copy.replaceChildren(svgIcon(state === 'copied' ? ICON_TICK : ICON_COPY));
    };
    setCopyState('idle');
    copy.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(box.dataset.raw || '');
        setCopyState('copied');
      } catch { setCopyState('failed'); }
      setTimeout(() => setCopyState('idle'), 1500);
    });
    bar.append(copy);
    article.append(bar);
  }
  (host || $('thread')).append(article);
  if (!host) maybeFollow();
  return box;
}

let streamBox = null;

const ACTIVE_STATES = ['created', 'context_preparing', 'queued', 'routing',
                       'running', 'validating'];
/* True from the moment Stop is pressed until the job actually stops, so the
 * button reports what is happening instead of looking unresponsive. */
let stopping = false;

/* Send and Stop share one slot: while work is running, Stop is the prominent
 * control, and it is restored the same way when an active conversation is
 * reopened. */
function setActive(state) {
  const active = ACTIVE_STATES.includes(state);
  const stop = $('cancel-btn');
  const send = $('send');
  if (!active) stopping = false;
  if (stop) {
    stop.hidden = !active;
    stop.disabled = stopping;
    stop.textContent = stopping ? 'Stopping…' : 'Stop';
  }
  if (send) send.hidden = active;
  setWorking(active);
  refreshSend();
}

/* The turning mark and the shining word, shared by Chat and Code. It reports
 * work that is genuinely running and nothing else: Chat drives it from the
 * job state the coordinator reports, Code turns it off in a finally, so a
 * failed proposal cannot leave it spinning over nothing. */
function setWorking(on) {
  const el = $('working');
  if (el) el.hidden = !on;
}

function setJobChip(state) {
  const chip = $('job-chip');
  if (!chip) return;
  chip.textContent = state ? state.replace(/_/g, ' ') : 'no job';
  chip.className = 'chip ' + (
    state === 'running' ? 'chip-running'
      : state === 'completed' ? 'chip-enforced'
        : ['failed', 'cancelled', 'denied'].includes(state) ? 'chip-fault'
          : state === 'interrupted' ? 'chip-caution' : 'chip-unknown');
}

let deltaCount = 0;
let deltaChars = 0;

/* One row per state change. Output deltas would otherwise flood the rail with
 * one line per token, so they collapse into a single rolling counter. */
function pushEvent(ev) {
  const ul = $('events');
  if (!ul) return;
  if (ev.data.kind === 'output.delta') {
    deltaCount += 1;
    deltaChars += ev.data.text.length;
    let row = ul.querySelector('li[data-stream]');
    if (!row) {
      row = document.createElement('li');
      row.dataset.stream = '1';
      const kind = document.createElement('span');
      kind.className = 'kind';
      kind.textContent = 'output';
      row.append(kind, document.createTextNode(' '),
                 Object.assign(document.createElement('span'), { className: 'count' }));
      ul.prepend(row);
    }
    row.querySelector('.count').textContent =
      `${deltaChars} chars in ${deltaCount} chunks`;
    return;
  }
  const li = document.createElement('li');
  const kind = document.createElement('span');
  kind.className = 'kind';
  const time = document.createElement('time');
  time.textContent = ev.occurred_at.slice(11, 19);
  /* Only state changes read as "previous → current". Anything else — a saved
     document, or a kind this page does not know yet — is named for what it
     is, never shown as a transition to "undefined". */
  let line;
  if (ev.data.kind === 'job.state' || ev.data.kind === 'attempt.state') {
    kind.textContent = ev.data.kind === 'job.state' ? 'job' : 'attempt';
    line = ` ${ev.data.previous || 'start'} → ${ev.data.current}`;
  } else if (ev.data.kind === 'artifact.created') {
    kind.textContent = 'document';
    const media = (ev.data.artifact && ev.data.artifact.media_type) || '';
    line = media ? ` saved (${media})` : ' saved';
  } else {
    kind.textContent = 'event';
    line = ` ${String(ev.data.kind || 'unknown')}`;
  }
  li.append(kind, document.createTextNode(line), time);
  ul.prepend(li);
  while (ul.children.length > 24) ul.lastElementChild.remove();
}

function onEvent(ev) {
  if (!activeJob || ev.job_id !== activeJob || ev.sequence <= lastSequence) return;
  pendingEvents.set(ev.sequence, ev);
  while (pendingEvents.has(lastSequence + 1)) {
    const next = pendingEvents.get(lastSequence + 1);
    pendingEvents.delete(++lastSequence);
    applyEvent(next);
  }
  if (pendingEvents.size) replayEvents();
}

function applyEvent(ev) {
  pushEvent(ev);
  const d = ev.data;
  if (d.kind === 'job.state') {
    jobState = d.current;
    renderLife(d.current);
    setJobChip(d.current);
    setActive(d.current);
    const done = ['completed', 'failed', 'cancelled', 'denied', 'interrupted'];
    if (done.includes(d.current)) {
      streamBox = null;
      // Reload from canonical state, then show which context actually ran.
      openChat(chatId)
        .then(showSelection)
        .catch((e) => notice('Could not refresh the conversation.', 'error', e.message));
    }
  } else if (d.kind === 'output.delta') {
    if (!streamBox) streamBox = turn('assistant', '');
    streamBox.dataset.raw = (streamBox.dataset.raw || '') + d.text;
    renderMarkdown(streamBox, streamBox.dataset.raw);
    maybeFollow();
  } else if (d.kind === 'attempt.state') {
    refreshAttempt();
  }
}

async function showSelection() {
  const id = activeJob;
  if (!id) return;
  const detail = await api(`/v1/job?job_id=${id}`).catch(() => null);
  if (activeJob !== id) return;
  const a = detail && detail.attempts[detail.attempts.length - 1];
  if (a && a.selection) contextNotice(a.selection);
}

async function refreshAttempt() {
  const id = activeJob;
  if (!id) return;
  const detail = await api(`/v1/job?job_id=${id}`).catch(() => null);
  if (activeJob !== id) return;
  if (!detail || !detail.attempts.length) return;
  const a = detail.attempts[detail.attempts.length - 1];
  const err = a.error_json ? JSON.parse(a.error_json) : null;
  const metrics = a.metrics_json ? JSON.parse(a.metrics_json) : {};
  kv($('attempt-kv'), [
    ['state', a.state],
    ['route reason', a.route_reason],
    ['runtime ms', a.runtime_ms, 'not measured'],
    ['stop reason', metrics.done_reason, 'not recorded'],
    ['output tokens', metrics.eval_count, 'not measured'],
    ['reply limit', metrics.output_token_limit, 'not recorded'],
    ['limit reached', metrics.limit_reason?.replace(/_/g, ' '), 'not reported'],
    ['detail', err ? err.message : metrics.done_reason === 'stop'
      ? 'Model finished normally' : null, 'not recorded'],
  ]);
}

/* ---- composer sizing and the context estimate ------------------------- */

/* Both composers start one line tall, grow with the text, stop at a maximum
 * and scroll inside themselves after that. Height is set from scrollHeight
 * rather than by counting characters, so wrapped lines, pasted blocks and
 * different fonts all measure correctly. */
const COMPOSER_MIN_ROWS = 1;
const COMPOSER_MAX_PX = 260;

function autogrow(input) {
  if (!input) return;
  // Collapse first: scrollHeight only shrinks if the box is allowed to.
  input.style.height = 'auto';
  const wanted = input.scrollHeight;
  const capped = Math.min(wanted, COMPOSER_MAX_PX);
  input.style.height = `${capped}px`;
  input.style.overflowY = wanted > COMPOSER_MAX_PX ? 'auto' : 'hidden';
}

/* Re-measure after anything that changes the text or the available width:
 * a restored draft, a switched chat or project, an attachment chip appearing,
 * a send that empties the box, and a window resize. */
function wireAutogrow(input) {
  if (!input) return;
  input.rows = COMPOSER_MIN_ROWS;
  input.style.resize = 'none';          // sizing is automatic, not dragged
  input.addEventListener('input', () => autogrow(input));
  window.addEventListener('resize', () => autogrow(input));
  autogrow(input);
}

/* ---- context indicator ------------------------------------------------ */

/* The figure comes from the coordinator, which uses context.py — the same code
 * that decides what actually gets sent. There is deliberately no second
 * estimator in this file: two counters would eventually disagree, and the one
 * on screen would be the wrong one. */
let contextState = null;
let contextTimer = null;
let contextPopover = null;

function shortTokens(value) {
  if (!Number.isFinite(value)) return '—';
  return value >= 1000 ? `${(value / 1000).toFixed(1)}k` : String(value);
}

function renderContextMeter() {
  const meter = $('context-meter');
  if (!meter) return;
  if (!contextState) { meter.hidden = true; return; }
  meter.hidden = false;
  $('context-figure').textContent =
    `Context ≈ ${shortTokens(contextState.used_tokens)}`
    + ` / ${shortTokens(contextState.budget_tokens)}`;
  if (contextState.scope === 'unknown')
    $('context-figure').textContent = 'Text estimate · fit unknown';
  meter.dataset.level = contextState.scope === 'unknown' ? 'unknown' : contextState.level;
  meter.setAttribute('aria-label', contextSentence(contextState));
  meter.title = contextSentence(contextState);
}

function contextSentence(state) {
  if (state.scope === 'unknown')
    return 'Text estimate only. The final model, files or skill may change how much fits.';
  if (!state.newest_fits) {
    return 'This message is too long to send on its own. Shorten it, or split '
      + 'it into two messages.';
  }
  if (state.omitted_count) {
    return `${state.omitted_count} earlier message(s) will not be sent with this `
      + 'request. They stay saved in this conversation. Start a new chat to give '
      + 'the model a fresh window, and carry over the details it still needs.';
  }
  if (state.level === 'near') {
    return 'This conversation is close to the amount the model can be given at '
      + 'once. Soon, earlier messages will stop being sent — starting a new chat '
      + 'with a short summary keeps the relevant context explicit.';
  }
  return `About ${state.used_tokens} of ${state.budget_tokens} tokens of room `
    + 'used. This is an estimate, not an exact count.';
}

let contextGeneration = 0;
async function refreshContext() {
  const generation = ++contextGeneration;
  const slot = currentSlot();
  const input = $('input');
  if (!$('context-meter')) return;
  try {
    const result = await api('/v1/context', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ chat_id: chatId, draft: input ? input.value : '',
        augmented: !!(selectedSkill() || reusedByChat.get(slot)?.length || !stagedRevision) }),
    });
    if (generation !== contextGeneration || slot !== currentSlot()) return;
    contextState = result;
  } catch (err) {
    if (generation !== contextGeneration || slot !== currentSlot()) return;
    contextState = null;
  }
  renderContextMeter();
}

/* Typing should not send a request per keystroke. */
function refreshContextSoon() {
  clearTimeout(contextTimer);
  contextTimer = setTimeout(refreshContext, 400);
}

function closeContextPopover(returnFocus) {
  if (!contextPopover) return;
  contextPopover.remove();
  contextPopover = null;
  const meter = $('context-meter');
  if (meter) {
    meter.setAttribute('aria-expanded', 'false');
    if (returnFocus) meter.focus();
  }
}

function openContextPopover() {
  closeContextPopover(false);
  const meter = $('context-meter');
  if (!meter || !contextState) return;
  const box = document.createElement('div');
  box.className = 'model-popover context-popover';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-label', 'How much of the conversation fits');

  const headline = document.createElement('p');
  headline.className = 'mp-name';
  headline.textContent = contextSentence(contextState);
  box.append(headline);

  const facts = document.createElement('dl');
  facts.className = 'facts';
  const rows = [
    ['Estimated use', `${contextState.used_tokens} tokens`],
    ['Room for the conversation', `${contextState.budget_tokens} tokens`],
    ['Model window', `${contextState.context_window} tokens`],
    ['Reserved for the reply', `${contextState.reply_allowance} tokens`],
    ['How it is counted', contextState.counting_method],
  ];
  for (const [key, value] of rows) {
    const div = document.createElement('div');
    const dt = document.createElement('dt'); dt.textContent = key;
    const dd = document.createElement('dd'); dd.textContent = value;
    div.append(dt, dd);
    facts.append(div);
  }
  box.append(facts);

  const note = document.createElement('p');
  note.className = 'mp-note';
  note.textContent = contextState.policy
    + ' The figure is an estimate from character counts, not the model’s own tokenizer.';
  box.append(note);

  document.body.append(box);
  const rect = meter.getBoundingClientRect();
  const height = box.getBoundingClientRect().height;
  box.style.left = `${Math.round(Math.max(8, rect.left))}px`;
  box.style.top = `${Math.round(Math.max(8, rect.top - height - 8))}px`;
  contextPopover = box;
  meter.setAttribute('aria-expanded', 'true');
  // Focus moves into the details so a keyboard or screen-reader user lands on
  // them; Escape or the meter returns it.
  headline.setAttribute('tabindex', '-1');
  headline.focus();
}

/* ---- capabilities, skills and attachments ---------------------------- */

const NEW_DRAFT_SLOT = '__new__';

/* 14px line icons, inline so the application requests no icon font. */
const ICONS = {
  chat: 'M3 4h10v7H6l-3 3z',
  document: 'M4 2h5l3 3v9H4z M9 2v3h3',
  compose: 'M3 11l7-7 3 3-7 7H3z',
  search: 'M7 2a5 5 0 1 0 3 9l3 3 1-1-3-3A5 5 0 0 0 7 2z',
  code: 'M6 4L2 8l4 4 M10 4l4 4-4 4',
  paperclip: 'M11 5L6 10a2 2 0 0 0 3 3l5-5a4 4 0 0 0-6-6L3 7',
};

function icon(name) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 16 16');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('stroke-width', '1.4');
  svg.setAttribute('stroke-linejoin', 'round');
  const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  path.setAttribute('d', ICONS[name] || ICONS.chat);
  svg.append(path);
  return svg;
}

let capabilities = [];
/* Skill selection is composer state for this session, kept per conversation so
 * switching back restores what was chosen. It is never sent as prompt text. */
const skillByChat = new Map();
const skillRevisionByChat = new Map();
let staged = [];                 // files selected but not yet sent
let availableSources = [];
const reusedByChat = new Map(), reuseRevisionByChat = new Map();
let plusMenu = null;

function currentSlot() {
  return chatId || NEW_DRAFT_SLOT;
}

/* The native bridge reads this to know which conversation a chosen file
 * belongs to. It is the only value the shell takes from the page. */
function publishSlot() {
  window.refinixDraftId = currentSlot();
}

function selectedSkill() {
  return skillByChat.get(currentSlot()) || null;
}

function bytes(n) {
  if (!Number.isFinite(n)) return '';
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${Math.round(n / 1024)} KB`;
  return `${(n / (1024 * 1024)).toFixed(1)} MB`;
}

async function loadCapabilities() {
  try {
    const body = await api('/v1/capabilities');
    capabilities = body.capabilities || [];
  } catch (err) {
    capabilities = [];
  }
  renderSkill();
}

function chooseSkill(id) {
  skillRevisionByChat.set(currentSlot(), (skillRevisionByChat.get(currentSlot()) || 0) + 1);
  const skill = capabilities.find((c) => c.id === id) || null;
  if (!skill || skill.kind === 'default') skillByChat.delete(currentSlot());
  else skillByChat.set(currentSlot(), skill);
  renderSkill();
  renderModelPill();
  refreshContextSoon();
  const input = $('input');
  if (input) input.focus();
}

/* The label is structured selection state, not editable prompt text: it lives
 * outside the textarea, is reachable by Tab, and Backspace at the start of an
 * empty-prefix request removes it. */
function renderSkill() {
  const chip = $('skill-chip');
  const status = $('skill-status');
  if (!chip) return;
  const skill = selectedSkill();
  const live = skill ? (capabilities.find((c) => c.id === skill.id) || skill) : null;
  if (live) skillByChat.set(currentSlot(), live);

  if (!live) {
    chip.hidden = true;
    if (status) { status.hidden = true; status.textContent = ''; }
    renderWorkflowChip();
    renderTaskRow();
    refreshSend();
    return;
  }
  chip.hidden = false;
  chip.dataset.available = String(live.state === 'available');
  const iconHost = $('skill-icon');
  iconHost.replaceChildren(icon(live.icon));
  const name = $('skill-name');
  name.textContent = live.name;
  name.setAttribute('aria-label', `Selected skill: ${live.name}. Activate to change it.`);
  $('skill-remove').setAttribute('aria-label', `Remove the ${live.name} skill`);
  if (status) {
    status.hidden = live.state === 'available';
    // The capability's own sentence already says what is missing; prefixing it
    // with the name only repeats it. What to do about it follows, because the
    // composer no longer carries a standing hint line to put it on.
    status.textContent = live.state === 'available' ? ''
      : `${live.detail} Remove the skill to send an ordinary request.`;
  }
  wireWorkflowChip();
  renderWorkflowChip();
  renderTaskRow();
  refreshSend();
}

/* The configuration row carries padding of its own, so an empty one would
 * leave a band of space above the prompt for no reason. It exists exactly
 * when something is in it. */
function renderTaskRow() {
  const row = $('composer-task');
  if (!row) return;
  const shown = [$('skill-chip'), $('workflow-chip')]
    .filter((el) => el && !el.hidden);
  row.hidden = shown.length === 0;
}

/* Send is disabled rather than quietly falling back to plain chat, because a
 * request sent under a skill that cannot run would be answered as if it had. */
function refreshSend() {
  const send = $('send');
  if (!send) return;
  const skill = selectedSkill();
  const blocked = !!(skill && skill.state !== 'available');
  send.disabled = sending || blocked;
  send.title = blocked ? `${skill.name} is not available yet.` : '';
}


/* ---- the model pill and its Reasoning switch -------------------------- */

/* One selected model per workflow, one Boolean per model. The choices live in
 * coordinator state, so they survive a restart and a fallback port; browser
 * storage is origin-scoped and would not. A submitted request snapshots the
 * value server-side, so
 * flipping the switch afterwards cannot change work already running. */
let models = [];
let modelSelections = {};
// What each workflow would use for a request right now, and why (status
// `model_choices`). Auto is the default; a stored key is a pinned model.
let modelChoices = {};
let modelPopover = null;

/* A model is named by its origin-qualified key ("ollama|qwen3.5:4b-q4_K_M",
 * "llama.cpp|gemma-3-4b-it-q4_k_m"): one family can be installed in both
 * runtimes, and the bare name cannot say which. Older rows carry only an id. */
const modelKey = (model) => (model && (model.key || model.id)) || null;
const modelLabel = (model) => (model && (model.display_name || model.id)) || '';
const isAuto = (scope) => !modelSelections[scope] || modelSelections[scope] === 'auto';

function chosenKey(scope = modelScope()) {
  if (!isAuto(scope)) return modelSelections[scope];
  return modelChoices[scope]?.key || null;
}

function modelScope() {
  if ($('code-composer')) return 'code';
  const skill = selectedSkill();
  if (skill?.id === 'search-documents') return null;
  return skill ? 'documents.generate' : 'chat';
}

function activeModel(scope = modelScope()) {
  const key = chosenKey(scope);
  return models.find((model) => modelKey(model) === key || model.id === key) || null;
}

function renderModelPill() {
  const pill = $('model-pill');
  if (!pill) return;
  const model = activeModel();
  const auto = isAuto(modelScope());
  pill.hidden = !model && !(auto && modelScope());
  if (pill.hidden) return;
  const name = model ? modelLabel(model) : 'no model yet';
  $('model-name').textContent = auto ? `Auto · ${name}` : name;
  const mark = $('model-reasoning');
  mark.hidden = !model?.reasoning;
  if (!model) {
    pill.setAttribute?.('aria-label',
                        'Model: Auto, no installed model can run this yet. Change it.');
    pill.title = modelChoices[modelScope()]?.refusal || '';
    return;
  }
  pill.setAttribute('aria-label', model.reasoning
    ? `Model ${auto ? 'Auto, now ' : ''}${modelLabel(model)}, reasoning on. Change it.`
    : `Model ${auto ? 'Auto, now ' : ''}${modelLabel(model)}, reasoning off. Change it.`);
  // A document skill running on the Chat-backed route is admitted under the
  // model's Chat profile, and the capability row says so with `model_scope`.
  const scope = (modelScope() === 'documents.generate'
    && selectedSkill()?.model_scope) || modelScope();
  pill.title = model.eligible_scopes?.includes(scope) ? ''
    : 'This model is not available for this workflow.';
}

function positionModelPopover() {
  const pill = $('model-pill');
  if (!pill || !modelPopover) return;
  const rect = pill.getBoundingClientRect();
  const { width, height } = modelPopover.getBoundingClientRect();
  let left = Math.max(8, rect.right - width);
  if (typeof window.innerWidth === 'number' && window.innerWidth > 0) {
    const maxLeft = Math.max(8, (window.innerWidth || 0) - width - 8);
    left = Math.min(left, maxLeft);
  }
  modelPopover.style.left = `${Math.floor(left)}px`;
  modelPopover.style.top = `${Math.round(Math.max(8, rect.top - height - 8))}px`;
}

function closeModelPopover(returnFocus) {
  if (!modelPopover) return;
  window.removeEventListener('resize', positionModelPopover);
  modelPopover.remove();
  modelPopover = null;
  const pill = $('model-pill');
  if (pill) {
    pill.setAttribute('aria-expanded', 'false');
    if (returnFocus) pill.focus();
  }
}

function openModelPopover() {
  closeModelPopover(false);
  const model = activeModel();
  const pill = $('model-pill');
  if (!pill || (!model && !isAuto(modelScope()))) return;

  const box = document.createElement('div');
  box.className = 'model-popover';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-label', 'Model settings');

  const name = document.createElement('p');
  name.className = 'mp-name';
  name.textContent = 'Choose an installed model';
  box.append(name);

  appendModelChoices(box, modelScope(),
                     modelScope() === 'code' ? 'Code model'
                     : modelScope() === 'chat' ? 'Chat model' : 'Document model');
  if (modelScope() === 'documents.generate') {
    // Reading scanned pages is Beta: its results are evidence, never an allow-list.
    appendModelChoices(box, 'documents.ocr', 'Document OCR model (Beta)');
  }
  if (selectedSkill()?.id === 'write-document') {
    appendDocumentChoices(box);
  }
  if ($('code-composer')) appendTargetChoices(box);

  const row = document.createElement('div');
  row.className = 'mp-row';
  const label = document.createElement('span');
  label.className = 'mp-label';
  label.id = 'mp-reasoning-label';
  label.textContent = 'Reasoning';
  // A real switch: role, state and keyboard activation, not a styled div.
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'mp-switch';
  toggle.setAttribute('role', 'switch');
  toggle.setAttribute('aria-labelledby', 'mp-reasoning-label');
  toggle.setAttribute('aria-checked', String(!!model?.reasoning));
  const canChoose = model?.eligible_scopes?.includes(modelScope())
    || model?.limited_scopes?.includes(modelScope());
  toggle.disabled = !canChoose;
  const state = document.createElement('span');
  state.className = 'mp-state';
  state.textContent = model?.reasoning ? 'On' : 'Off';
  toggle.append(state);
  row.append(label, toggle);
  box.append(row);

  const note = document.createElement('p');
  note.className = 'mp-note';
  note.textContent = canChoose
    ? 'On lets the model work through the problem first. Slower, and it can use '
      + 'the whole reply budget before answering. Models without a reasoning '
      + 'switch run without one.'
    : model ? 'This model is not available for this workflow, so reasoning cannot change.'
      : 'No installed model can run this workflow yet. Settings → Models '
        + 'lists what can be downloaded or imported.';
  box.append(note);

  toggle.addEventListener('click', async () => {
    const next = toggle.getAttribute('aria-checked') !== 'true';
    toggle.disabled = true;
    try {
      const saved = await api('/v1/model/reasoning', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: modelKey(model), enabled: next }),
      });
      model.reasoning = saved.reasoning;
      toggle.setAttribute('aria-checked', String(saved.reasoning));
      state.textContent = saved.reasoning ? 'On' : 'Off';
      renderModelPill();
    } catch (err) {
      notice('That setting could not be saved.', 'error', err.message);
    } finally {
      toggle.disabled = !canChoose;
    }
  });

  document.body.append(box);
  modelPopover = box;
  positionModelPopover();
  window.addEventListener('resize', positionModelPopover);
  pill.setAttribute('aria-expanded', 'true');
  toggle.focus();
}

/* The row is a name and a location inside one narrow popover, and the name is
 * the identity: "qwen3.5:4b-q4_K_M" and "qwen3:4b" differ only in the middle,
 * so a name clipped to "qwen…" names nothing. The location prose is wider than
 * the name it was displacing, and it reads just as clearly short.
 *
 * The long forms come from the coordinator and name a ROLE, not an operating
 * system — the earlier 'Mac' and 'Ubuntu' were the two machines the prototype
 * was built on, and every other computer they were shown on they described
 * wrongly. Anything the coordinator sends that is not shortened here is
 * displayed as it arrived. */
const LOCATION_SHORT = { 'this computer': 'here', 'paired worker': 'worker' };

function locationLabel(locations) {
  if (!locations?.length) return 'not installed';
  return locations.map((where) => LOCATION_SHORT[where] || where).join(' + ');
}

/* Write Document's two choices, made before the request and sent with it.
 * They are structured selection state like the skill chip, not prompt text:
 * the coordinator stores them on the job, so a reopened conversation reports
 * the file and the workflow that actually ran. */
const OUTPUT_FORMATS = [
  { id: 'docx', name: 'Word (.docx)', tag: 'default' },
  { id: 'pdf', name: 'PDF (.pdf)', tag: '' },
];

/* Only the formats this computer can actually write.
 *
 * Word is portable and is always here; PDF writing still needs the macOS
 * frameworks. Offering it anyway on a computer without them produced a picker
 * that accepted the choice and a request that failed at Send — so the
 * coordinator says which formats it can write, and an unwritable one is shown
 * disabled with the reason rather than hidden, because a format that silently
 * vanishes looks like a bug. */
function outputFormatChoices(documents) {
  const writable = documents && documents.generates;
  // Before the first status arrives — and against a coordinator that does not
  // send this — nothing is disabled. Guessing "unavailable" from a missing
  // answer would switch off a working format, and the coordinator still
  // refuses an unwritable one at Send with the real reason.
  if (!Array.isArray(writable)) return OUTPUT_FORMATS;
  const why = documents.generate_detail || {};
  return OUTPUT_FORMATS.map((format) => (
    writable.includes(format.id)
      ? format
      : { ...format, disabled: true,
          tag: why[format.id] ? 'unavailable here' : 'unavailable' }));
}

/* Keep the selection on something that can be written. A format that became
 * unavailable must not stay selected and fail at Send. */
function usableOutputFormat(documents) {
  const choices = outputFormatChoices(documents);
  const current = choices.find((format) => format.id === outputFormat);
  if (current && !current.disabled) return outputFormat;
  const usable = choices.find((format) => !format.disabled);
  return usable ? usable.id : outputFormat;
}
const APPROVAL_NOTE_WORKFLOW = 'inspection_report_to_approval_note';
const DOC_WORKFLOWS = [
  { id: 'general_document', name: 'General document', tag: 'default' },
  { id: APPROVAL_NOTE_WORKFLOW,
    name: 'Inspection approval note', tag: 'cited' },
];

let outputFormat = 'docx';
let docWorkflow = 'general_document';

/* The workflow, shown where the skill is shown.
 *
 * The control already existed and already sent the right value; it lived
 * inside the model-settings popover, which is not where anyone looks for it.
 * A real run attached an inspection report and an SOP, asked in plain English
 * for a grounded approval note, and got the general document route — because
 * nothing in the composer offered the choice. This renders the same single
 * `docWorkflow` state beside the skill chip, so the selection is visible
 * before Send. `DOC_WORKFLOWS` stays the one list both controls read. */
function renderWorkflowChip() {
  const chip = $('workflow-chip');
  const select = $('workflow-select');
  const hint = $('workflow-hint');
  if (!chip || !select) return;
  const writing = selectedSkill()?.id === 'write-document';
  chip.hidden = !writing;
  if (hint) { hint.hidden = true; hint.textContent = ''; }
  if (!writing) return;
  if (select.children.length !== DOC_WORKFLOWS.length) {
    select.replaceChildren(...DOC_WORKFLOWS.map((choice) => {
      const option = document.createElement('option');
      option.value = choice.id;
      option.textContent = choice.name;
      return option;
    }));
  }
  select.value = docWorkflow;
  select.setAttribute('aria-label', 'Document workflow');
  if (hint && docWorkflow === APPROVAL_NOTE_WORKFLOW) {
    // Said only for the workflow that reads the files positionally, because
    // that is the one where the order of the attachments changes the result.
    hint.hidden = false;
    hint.textContent = 'First attachment is treated as the inspection report. '
      + 'Additional files are optional references.';
  }
}

function wireWorkflowChip() {
  const select = $('workflow-select');
  if (!select || select.dataset.workflowWired) return;
  select.dataset.workflowWired = 'true';
  select.addEventListener('change', () => {
    docWorkflow = select.value;
    renderWorkflowChip();
    renderTaskRow();
    renderModelPill();
  });
}

function appendDocumentChoices(box) {
  const documents = lastStatus && lastStatus.documents;
  outputFormat = usableOutputFormat(documents);
  appendChoiceGroup(box, 'Save as', outputFormatChoices(documents), outputFormat,
    (id) => { outputFormat = id; });
  appendChoiceGroup(box, 'Workflow', DOC_WORKFLOWS, docWorkflow, (id) => {
    docWorkflow = id;
    renderWorkflowChip();
    renderTaskRow();
  });
  const note = document.createElement('p');
  note.className = 'mp-note';
  note.textContent = docWorkflow === 'general_document'
    ? 'A general document is written from your request and any files you '
      + 'attach. Ask to save or convert the previous answer and it is copied '
      + 'with the same wording, without asking the model again.'
    : 'The fixed inspection workflow. It needs a report attached, checks every '
      + 'citation against the pages it read, and leaves unresolved values '
      + 'unresolved.';
  box.append(note);
}

function appendChoiceGroup(box, labelText, choices, current, onPick) {
  const group = document.createElement('div');
  group.className = 'mp-choices';
  group.setAttribute('role', 'radiogroup');
  group.setAttribute('aria-label', labelText);
  const label = document.createElement('p');
  label.className = 'mp-label';
  label.textContent = labelText;
  group.append(label);
  const rows = document.createElement('div');
  rows.className = 'mp-models';
  for (const choice of choices) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'mp-model';
    const selected = current === choice.id;
    button.dataset.selected = String(selected);
    button.setAttribute('role', 'radio');
    button.setAttribute('aria-checked', String(selected));
    appendModelChoiceParts(button, selected, choice.name, choice.tag);
    // A choice this computer cannot carry out is shown and refused, not
    // hidden: a control that disappears reads as a fault.
    button.disabled = Boolean(choice.disabled);
    button.onclick = () => {
      if (choice.disabled) return;
      onPick(choice.id);
      closeModelPopover(false);
      openModelPopover();
      renderModelPill();
    };
    rows.append(button);
  }
  group.append(rows);
  box.append(group);
}

function appendModelChoices(box, scope, labelText) {
  const group = document.createElement('div');
  group.className = 'mp-choices';
  group.setAttribute('role', 'radiogroup');
  group.setAttribute('aria-label', labelText);
  const label = document.createElement('p');
  label.className = 'mp-label';
  label.textContent = labelText;
  group.append(label);

  // Auto: Refinix chooses an installed model for each request from what it
  // needs. The tag says what Auto would use now, or why nothing can run.
  const auto = document.createElement('button');
  auto.type = 'button';
  auto.className = 'mp-model';
  auto.setAttribute('role', 'radio');
  const autoSelected = isAuto(scope);
  auto.dataset.selected = String(autoSelected);
  auto.setAttribute('aria-checked', String(autoSelected));
  const now = models.find((m) => modelKey(m) === modelChoices[scope]?.key);
  appendModelChoiceParts(auto, autoSelected, 'Auto',
    now ? `now ${modelLabel(now)}` : 'no installed model fits yet');
  auto.title = modelChoices[scope]?.reason || modelChoices[scope]?.refusal || '';
  auto.onclick = async () => {
    auto.disabled = true;
    try {
      await api('/v1/model/select', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ scope, model: 'auto' }),
      });
      await loadStatus();
      closeModelPopover(true);
    } catch (err) {
      notice('Auto could not be chosen.', 'error', err.message);
      auto.disabled = false;
    }
  };
  group.append(auto);

  for (const candidate of models) {
    // Only models on this computer (or a paired worker) are choices; a model
    // offered for download is chosen in Settings → Models instead.
    if (!candidate.installed) continue;
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'mp-model';
    const selected = !isAuto(scope) && modelSelections[scope] === modelKey(candidate);
    const limited = candidate.limited_scopes?.includes(scope);
    const unavailable = !limited && !candidate.eligible_scopes?.includes(scope);
    button.dataset.selected = String(selected);
    button.setAttribute('role', 'radio');
    button.setAttribute('aria-checked', String(selected));
    const location = locationLabel(candidate.locations)
      + (candidate.runtime_label ? ` · ${candidate.runtime_label}` : '');
    const why = candidate.locality === 'remote' ? 'runs on another host'
      : candidate.locality === 'unknown' ? 'locality not confirmed'
      : !candidate.enabled ? 'switched off' : 'unavailable for this workflow';
    // A model Auto would not use is still the person's to choose; say why
    // before they choose it, not only in the record afterwards.
    const caution = candidate.auto_excluded?.[scope]
      ? `Auto does not use it for ${SCOPE_WORDS[scope] || scope}: its check here did not `
        + 'finish within the check limit'
      : candidate.limited_to?.length
        ? `Documented for ${candidate.limited_to.map((r) => STRENGTH_WORDS[r] || r).join(', ')} only`
        : null;
    appendModelChoiceParts(button, selected, modelLabel(candidate),
      unavailable ? `${location} — ${why}` : limited ? `${location} — limited to plain Chat` : location);
    if (caution && !unavailable) {
      const note = document.createElement('span');
      note.className = 'mp-model-caution';
      note.textContent = caution;
      button.append(note);
      button.title = caution;
    }
    button.disabled = unavailable;
    button.onclick = async () => {
      button.disabled = true;
      try {
        await api('/v1/model/select', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ scope, model: modelKey(candidate) }),
        });
        await loadStatus();
        closeModelPopover(true);
        if (caution) {
          notice(`Chosen: ${modelLabel(candidate)}`, 'error',
                 `${caution}. Its answers here may not be useful. Choose Auto to go back.`);
        }
      } catch (err) {
        notice('That model could not be selected.', 'error', err.message);
        button.disabled = false;
      }
    };
    group.append(button);
  }
  box.append(group);
}

function appendModelChoiceParts(button, selected, name, tag) {
  const tick = document.createElement('span');
  tick.className = 'mp-tick';
  tick.textContent = selected ? '✓' : '';
  const modelName = document.createElement('span');
  modelName.className = 'mp-model-name';
  modelName.textContent = name;
  const modelTag = document.createElement('span');
  modelTag.className = 'mp-tag';
  modelTag.textContent = tag;
  button.append(tick, modelName, modelTag);
}

/* ---- attachments ------------------------------------------------------ */

let slotGeneration = 0;
let stagedRevision = null;
let stagedSlot = null;
const busySlots = new Set();

async function loadStaged() {
  const slot = currentSlot();
  const generation = ++slotGeneration;
  const current = () => generation === slotGeneration && currentSlot() === slot;
  stagedRevision = null;
  if (stagedSlot !== slot) {
    staged = [];
    stagedSlot = slot;
    renderStaged();
  }
  try {
    const result = await api('/v1/attachments?chat_id=' + encodeURIComponent(slot));
    if (!current()) return;
    if (result.slot !== slot || !result.revision || !Array.isArray(result.attachments))
      throw new Error('The file list is incomplete.');
    staged = result.attachments;
    stagedRevision = result.revision;
    renderStaged();
    refreshContextSoon();
  } catch (err) {
    if (current()) notice('Selected files could not be confirmed. Refresh before sending.',
                          'warn', err.message);
  }
}

async function changeSelection(operation) {
  const slot = currentSlot();
  if (busySlots.has(slot) || sending) {
    notice('Wait for the current request or file selection to finish.', 'warn');
    return;
  }
  busySlots.add(slot);
  ++slotGeneration;
  stagedRevision = null;
  try {
    await operation(slot);
  } finally {
    busySlots.delete(slot);
    if (currentSlot() === slot) await loadStaged();
  }
}

function attachmentRow(record, onRemove) {
  const li = document.createElement('li');
  li.className = 'attachment';
  li.append(icon('paperclip'));
  const name = document.createElement('span');
  name.className = 'a-name';
  name.textContent = record.filename;            // escaped as text, never markup
  const meta = document.createElement('span');
  meta.className = 'a-meta';
  meta.textContent = bytes(record.byte_size);
  if (!onRemove && typeof record.extracted === 'boolean') {
    meta.textContent += record.extracted ? ' · extraction recorded' : ' · extraction unknown';
    if (record.extraction_notes?.length)
      meta.textContent += ' · ' + record.extraction_notes.join(' ');
  }
  li.append(name, meta);
  if (onRemove) {
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'a-remove';
    remove.textContent = '×';
    remove.setAttribute('aria-label', `Remove ${record.filename}`);
    remove.onclick = () => onRemove(record);
    li.append(remove);
  }
  return li;
}

/* A generated document, with its export gated on a recorded approval. */
function artifactRow(artifact) {
  const li = document.createElement('li');
  li.className = 'attachment artifact-row';
  li.append(icon('document'));
  const name = document.createElement('span');
  name.className = 'a-name';
  name.textContent = artifact.filename;      // text only, never markup
  const meta = document.createElement('span');
  meta.className = 'a-meta';
  meta.textContent = `${bytes(artifact.byte_size)} · `
    + (artifact.validation.pages ? artifact.validation.pages + ' page(s)'
      : artifact.validation.paragraphs + ' paragraphs')
    + (!artifact.validation.prompt_scope && ['general_document', APPROVAL_NOTE_WORKFLOW].includes(artifact.workflow)
      ? ' · input scope unknown' : '')
    + (artifact.state === 'exported' ? ' · saved' : '');
  const save = document.createElement('button');
  save.type = 'button';
  save.className = 'btn';
  save.textContent = 'Save a copy';
  save.onclick = () => exportArtifact(artifact);
  li.append(name, meta, save);
  return li;
}

/* Saving a copy outside Refinix's storage is a separate decision, recorded
 * before a single byte leaves. Being generated is not permission to leave. */
async function exportArtifact(artifact) {
  let pending;
  try {
    pending = await api('/v1/artifact/approve-export', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ artifact_id: artifact.artifact_id }),
    });
  } catch (err) {
    notice('That document could not be prepared for saving.', 'error', err.message);
    return;
  }
  const approval = pending.needs_approval;
  const yes = await confirmDialog(
    `Save ${artifact.filename} outside Refinix?`,
    'The file leaves the folder Refinix manages and is no longer tracked by it. '
    + 'Check the document and its input limitations before using it.', 'Save a copy');
  if (!yes) {
    await api('/v1/code/decision', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ approval_id: approval.approval_id, approved: false }),
    }).catch(() => {});
    notice('Nothing was saved.', 'warn', 'A denied request stays denied.');
    return;
  }
  try {
    await api('/v1/code/decision', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ approval_id: approval.approval_id, approved: true }),
    });
  } catch (err) {
    notice('That approval could not be recorded.', 'error', err.message);
    return;
  }
  try {
    const response = await fetch('/v1/artifact/export', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ artifact_id: artifact.artifact_id,
                             approval_id: approval.approval_id }),
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const blob = await response.blob();
    const href = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = href;
    anchor.download = artifact.filename;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    URL.revokeObjectURL(href);
  } catch (err) {
    notice('That document could not be saved.', 'error', err.message);
  }
}

function renderStaged() {
  const host = $('attachments');
  if (!host) return;
  const reused = reusedByChat.get(currentSlot()) || [];
  host.replaceChildren(
    ...staged.map((a) => attachmentRow(a, removeStaged)),
    ...reused.map((a) => attachmentRow({...a, filename: `Reuse: ${a.filename}`}, removeReused)));
  host.hidden = staged.length + reused.length === 0;
}

function chooseReuse(record) {
  const slot = currentSlot(), chosen = reusedByChat.get(slot) || [];
  if (!chosen.some(a => a.attachment_id === record.attachment_id))
    reusedByChat.set(slot, [...chosen, record]);
  reuseRevisionByChat.set(slot, (reuseRevisionByChat.get(slot) || 0) + 1);
  renderStaged();
  refreshContextSoon();
}

function removeReused(record) {
  const slot = currentSlot();
  reusedByChat.set(slot, (reusedByChat.get(slot) || [])
    .filter(a => a.attachment_id !== record.attachment_id));
  reuseRevisionByChat.set(slot, (reuseRevisionByChat.get(slot) || 0) + 1);
  renderStaged();
  refreshContextSoon();
}

function removeStaged(record) {
  return changeSelection(() => removeUpload(record));
}

async function removeUpload(record) {
  try {
    const removal = await api('/v1/attachment/delete', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ attachment_id: record.attachment_id }),
    });
    if (removal?.pending_file_cleanup) {
      notice('Some stored files could not be removed. Refinix will retry at startup.', 'warn');
    }
  } catch (err) {
    notice('That file could not be removed.', 'error', err.message);
    return;
  }

}

/* One intake path for both the native picker and the browser file input: the
 * bytes go to the coordinator, which bounds the size, checks the type and
 * chooses the stored name. No filesystem path is ever sent from this page. */
function stageFiles(files) {
  return changeSelection(slot => uploadFiles(Array.from(files), slot));
}

async function uploadFiles(files, slot) {
  const rejected = [];
  for (const [index, file] of files.entries()) {
    if (index >= 10) {
      rejected.push(file.name + ' — selection limit exceeded');
      continue;
    }
    try {
      const data = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onerror = () => reject(new Error('the file could not be read'));
        reader.onload = () => resolve(String(reader.result).split(',')[1] || '');
        reader.readAsDataURL(file);
      });
      await api('/v1/attachments', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ chat_id: slot, filename: file.name, data }),
      });
    } catch (err) {
      rejected.push(`${file.name}: ${err.message}`);
    }
  }
  renderStaged();
  if (rejected.length) {
    notice(`${rejected.length} file${rejected.length === 1 ? ' was' : 's were'} not attached.`,
           'warn', rejected.join(' • '));
  }
}

/* The shell owns intake. Reload the original slot after the picker returns. */
function stageFromNative() {
  return changeSelection(pickNativeFiles);
}

async function pickNativeFiles(slot) {
  try {
    const result = await window.pywebview.api.choose_files(slot);
    if (result.slot && result.slot !== slot) {
      notice('The chosen files belong to a different conversation. Check that draft.', 'warn');
      if (result.slot === currentSlot()) await loadStaged();
    }
    for (const bad of result.rejected || []) {
      notice(`${bad.filename || 'That file'} was not attached.`, 'warn', bad.reason);
    }
  } catch (err) {
    notice('The file picker could not be opened.', 'error', err.message);
  }
}

function pickFiles() {
  if (window.pywebview && window.pywebview.api && window.pywebview.api.choose_files) {
    stageFromNative();
  } else {
    $('file-input').click();
  }
}

/* ---- the + menu ------------------------------------------------------- */

function closePlusMenu() {
  if (!plusMenu) return;
  plusMenu.remove();
  plusMenu = null;
  const button = $('plus-btn');
  if (button) button.setAttribute('aria-expanded', 'false');
}

function openPlusMenu() {
  closePlusMenu();
  const button = $('plus-btn');
  const menu = document.createElement('div');
  menu.className = 'plus-menu';
  menu.setAttribute('role', 'menu');

  const entry = (name, sub, iconName, handler, state) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('role', 'menuitem');
    if (state) b.dataset.state = state;
    const glyph = document.createElement('span');
    glyph.append(icon(iconName));
    const text = document.createElement('span');
    const title = document.createElement('span');
    title.className = 'm-name';
    title.textContent = name;
    text.append(title);
    if (sub) {
      const s = document.createElement('span');
      s.className = 'm-sub';
      s.textContent = sub;
      text.append(s);
    }
    b.append(glyph, text);
    b.onclick = () => { closePlusMenu(); handler(); };
    menu.append(b);
    return b;
  };

  const files = document.createElement('p');
  files.className = 'menu-label';
  files.textContent = 'Attach';
  menu.append(files);
  entry('Add files…', 'Images, PDFs and documents from this computer',
        'paperclip', pickFiles);
  if (chatId && availableSources.length) {
    const chosen = reusedByChat.get(currentSlot()) || [];
    for (const source of availableSources) {
      if (!chosen.some(a => a.attachment_id === source.attachment_id))
        entry(`Reuse ${source.filename}`, 'Earlier source in this conversation',
              'paperclip', () => chooseReuse(source));
    }
  }

  const skillLabel = document.createElement('p');
  skillLabel.className = 'menu-label';
  skillLabel.textContent = 'Skills';
  menu.append(skillLabel);
  for (const cap of capabilities) {
    if (cap.kind === 'default') continue;
    entry(cap.name,
          cap.state === 'available' ? cap.summary : cap.detail,
          cap.icon, () => chooseSkill(cap.id),
          cap.state === 'available' ? 'available' : 'unavailable');
  }
  if (selectedSkill()) {
    entry('Plain request', 'Remove the selected skill', 'chat',
          () => chooseSkill(null));
  }

  document.body.append(menu);
  const rect = button.getBoundingClientRect();
  const height = menu.getBoundingClientRect().height;
  menu.style.left = `${Math.round(rect.left)}px`;
  menu.style.top = `${Math.round(Math.max(8, rect.top - height - 6))}px`;
  plusMenu = menu;
  button.setAttribute('aria-expanded', 'true');
  menu.querySelector('button').focus();
}

/* ---- conversation management ----------------------------------------- */

const NEW_CHAT_DRAFT = '__new__';
let searchTimer = null;
let draftTimer = null;
let draftVersion = 0;
let draftReady = false;
// ponytail: serialize saves in this browser; concurrent-tab editing is not merged.
let draftWrites = Promise.resolve();
let openMenu = null;

/* Drafts live in coordinator state, so they survive a refresh or restart.
 * They are never sent to the model and never appear in search or export. */
async function loadDraft(id) {
  const input = $('input');
  if (!input) return;
  const version = ++draftVersion;
  draftReady = false;
  input.value = '';
  if ($('draft-mark')) $('draft-mark').hidden = true;
  await draftWrites.catch(() => {});
  if (chatId !== id || draftVersion !== version) return;
  try {
    const { text } = await api(`/v1/draft?chat_id=${encodeURIComponent(id || NEW_CHAT_DRAFT)}`);
    if (chatId !== id || draftVersion !== version) return;
    input.value = text || '';
    draftReady = true;
    if ($('draft-mark')) $('draft-mark').hidden = !text;
  } catch (err) {
    if (chatId === id && draftVersion === version)
      notice('Could not restore this draft.', 'error', err.message);
  }
}

function saveDraftSoon(immediate = false) {
  const input = $('input');
  if (!input || !draftReady) return draftWrites;
  clearTimeout(draftTimer);
  const body = JSON.stringify({ chat_id: chatId || NEW_CHAT_DRAFT, text: input.value });
  const save = () => {
    draftWrites = draftWrites.catch(() => {}).then(() => api('/v1/draft', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body,
    }));
    draftWrites.catch((err) => notice('Draft could not be saved.', 'error', err.message));
    return draftWrites;
  };
  if (immediate) return save();
  draftTimer = setTimeout(save, 600);
  return draftWrites;
}

function closeMenu() {
  if (openMenu) { openMenu.remove(); openMenu = null; }
}

function confirmDialog(title, body, danger) {
  return new Promise((resolve) => {
    const dlg = document.createElement('dialog');
    dlg.className = 'confirm';
    const h = document.createElement('h2'); h.textContent = title;
    const p = document.createElement('p'); p.textContent = body;
    const row = document.createElement('div'); row.className = 'row';
    const cancel = document.createElement('button');
    cancel.className = 'btn'; cancel.textContent = 'Cancel';
    const ok = document.createElement('button');
    ok.className = 'btn'; ok.textContent = danger;
    if (danger) ok.dataset.danger = '1';
    row.append(cancel, ok);
    dlg.append(h, p, row);
    document.body.append(dlg);
    const done = (v) => { dlg.close(); dlg.remove(); resolve(v); };
    cancel.onclick = () => done(false);
    ok.onclick = () => done(true);
    dlg.addEventListener('cancel', (e) => { e.preventDefault(); done(false); });
    dlg.showModal();
    cancel.focus();                    // Cancel focused, per the destructive-action rule
  });
}

function rowMenu(anchor, chat) {
  closeMenu();
  const menu = document.createElement('div');
  menu.className = 'row-menu';
  menu.setAttribute('role', 'menu');
  const rect = anchor.getBoundingClientRect();
  menu.style.left = `${Math.round(rect.left)}px`;
  menu.style.top = `${Math.round(rect.bottom + 4)}px`;

  const item = (label, fn, danger) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.setAttribute('role', 'menuitem');
    b.textContent = label;
    if (danger) b.dataset.danger = '1';
    b.onclick = async () => { closeMenu(); await fn(); };
    menu.append(b);
    return b;
  };

  item('Rename', () => startRename(chat));
  item(chat.pinned ? 'Unpin' : 'Pin', async () => {
    await api('/v1/chat/pin', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ chat_id: chat.chat_id, pinned: !chat.pinned }),
    }).catch((e) => notice('Could not change the pin.', 'error', e.message));
    loadChats();
  });
  item('Export as Markdown', () => downloadExport(chat, 'md'));
  item('Export as plain text', () => downloadExport(chat, 'txt'));
  const remove = item('Delete chat', () => deleteChat(chat), true);
  remove.disabled = true;
  remove.title = 'Checking for unfinished work…';
  api(`/v1/jobs?chat_id=${encodeURIComponent(chat.chat_id)}`).then(({ jobs }) => {
    const busy = jobs.some((j) => !['completed', 'failed', 'cancelled', 'denied', 'interrupted'].includes(j.state));
    remove.disabled = busy;
    remove.title = busy ? 'Stop the response before deleting this chat.' : '';
    remove.textContent = busy ? 'Delete chat — stop the response first' : 'Delete chat';
  }).catch(() => { remove.title = 'Could not check this chat. Reopen the menu to retry.'; });

  document.body.append(menu);
  openMenu = menu;
  menu.querySelector('button').focus();
}

async function deleteChat(chat) {
    const yes = await confirmDialog(
      `Delete “${chat.title}”?`,
      'Its messages and run history will be removed. This cannot be undone.',
      'Delete chat');
    if (!yes) return;
    try {
      const removal = await api('/v1/chat/delete', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ chat_id: chat.chat_id }),
      });
      if (removal?.pending_file_cleanup) {
        notice('Some stored files could not be removed. Refinix will retry at startup.', 'warn');
      }
    } catch (err) {
      notice('Could not delete the chat.', 'error', err.message);
      return;
    }
    if (chat.chat_id === chatId) {
      clearTimeout(draftTimer);
      draftReady = false;
      newChat();
    }
    loadChats();
}

/* Export is an explicit download of saved history. The link is created,
 * clicked and revoked in one gesture; nothing is fetched remotely. */
async function downloadExport(chat, fmt) {
  try {
    const url = `/v1/export?chat_id=${encodeURIComponent(chat.chat_id)}&format=${fmt}`;
    const resp = await fetch(url);
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    const blob = await resp.blob();
    const disposition = resp.headers.get('Content-Disposition') || '';
    const encoded = disposition.match(/filename\*=UTF-8''([^;]+)/i)?.[1];
    const name = encoded ? decodeURIComponent(encoded)
      : disposition.match(/filename="([^"]+)"/)?.[1] || `conversation.${fmt}`;
    const href = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = href; a.download = name;
    document.body.append(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(href);
  } catch (err) {
    notice('Could not export this conversation.', 'error', err.message);
  }
}

function startRename(chat) {
  const row = document.querySelector(`[data-chat="${chat.chat_id}"]`);
  if (!row) return;
  const input = document.createElement('input');
  input.className = 'rename-input';
  input.value = chat.title;              // current title prefilled
  input.setAttribute('aria-label', 'Rename conversation');
  const button = row.querySelector('.nav-item');
  button.replaceWith(input);
  input.focus();
  input.select();
  const finish = async (save) => {
    if (!save) { loadChats(); return; }
    try {
      await api('/v1/chat/rename', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ chat_id: chat.chat_id, title: input.value }),
      });
    } catch (err) {
      notice('Could not rename this conversation.', 'error', err.message);
    }
    loadChats();
  };
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.isComposing) { e.preventDefault(); finish(true); }
    if (e.key === 'Escape') { e.preventDefault(); finish(false); }
  });
  input.addEventListener('blur', () => finish(true));
}

function chatRow(chat, snippet) {
  const row = document.createElement('div');
  row.className = 'chat-row';
  row.dataset.chat = chat.chat_id;

  const open = document.createElement('button');
  open.className = 'nav-item';
  open.type = 'button';
  if (chat.chat_id === chatId) open.setAttribute('aria-current', 'true');
  if (chat.pinned) {
    const pin = document.createElement('span');
    pin.className = 'pin-mark';
    pin.textContent = '📌';
    pin.title = 'Pinned';
    open.append(pin);                  // a mark, not colour alone
  }
  const title = document.createElement('span');
  title.className = 'title';
  title.textContent = chat.title;
  open.append(title);
  if (snippet) {
    const s = document.createElement('span');
    s.className = 'snippet';
    s.textContent = snippet;           // escaped as text, never markup
    open.append(s);
  }
  open.onclick = () => openChat(chat.chat_id);

  const menu = document.createElement('button');
  menu.className = 'row-menu-btn';
  menu.type = 'button';
  menu.textContent = '⋯';
  menu.setAttribute('aria-label', `Actions for ${chat.title}`);
  menu.setAttribute('aria-haspopup', 'menu');
  menu.onclick = (e) => { e.stopPropagation(); rowMenu(menu, chat); };

  row.append(open, menu);
  return row;
}

let listGeneration = 0;
let activeSearch = '';

async function runSearch(term) {
  activeSearch = term;
  const generation = ++listGeneration;
  const state = $('search-state');
  const list = $('chat-list');
  if (!term.trim()) { state.hidden = true; loadChats(); return; }
  state.hidden = false;
  state.textContent = 'Searching…';
  try {
    const { results } = await api(`/v1/search?q=${encodeURIComponent(term)}`);
    if (generation !== listGeneration) return;
    if (!results.length) {
      state.textContent = `No conversations match “${term}”.`;
      list.replaceChildren();
      return;
    }
    state.textContent = `${results.length} match${results.length === 1 ? '' : 'es'}`;
    list.replaceChildren();
    for (const r of results) {
      list.append(chatRow(
        { chat_id: r.chat_id, title: r.title, pinned: r.pinned },
        r.field === 'title' ? null : `${r.field}: ${r.snippet}`));
    }
  } catch (err) {
    if (generation !== listGeneration) return;
    state.textContent = `Search failed: ${err.message}`;
    list.replaceChildren();
  }
}

async function loadChats() {
  if (activeSearch.trim()) return runSearch(activeSearch);
  const generation = ++listGeneration;
  let chats;
  try {
    ({ chats } = await api('/v1/chats'));
  } catch (err) {
    if (generation === listGeneration) notice('Could not refresh conversations.', 'warn', err.message);
    return;
  }
  if (generation !== listGeneration) return;
  const list = $('chat-list');
  list.replaceChildren();
  for (const c of chats) list.append(chatRow(c));
}

/* Only the newest openChat() may commit.
 *
 * Comparing chatId alone cannot tell two concurrent loads of the SAME chat
 * apart, so a slower earlier response could overwrite a newer render. Each
 * invocation takes the next number and checks it still holds it. */
let openGeneration = 0;

/* Optional per-message extras are parsed defensively: one malformed field is
 * a missing note, never a missing message. */
function messageNote(raw) {
  if (!raw) return null;
  let message;
  try {
    const parsed = typeof raw === 'string' ? JSON.parse(raw) : raw;
    message = parsed && typeof parsed.message === 'string' ? parsed.message : null;
  } catch { message = null; }
  if (!message) return null;
  const note = document.createElement('p');
  note.className = 'chip-caution';
  note.textContent = message;
  return note;
}

/* Build the whole replacement view off-screen, then swap it in once. */
function buildThread(messages) {
  const host = document.createDocumentFragment();
  if (!messages.length) {
    turn('assistant', 'No messages in this conversation yet.', null, true, host);
    return host;
  }
  for (const m of messages) {
    const attachments = Array.isArray(m.attachments) ? m.attachments : null;
    const box = turn(m.role, typeof m.text === 'string' ? m.text : '',
                     attachments, false, host, m.skill_id,
                     Array.isArray(m.artifacts) ? m.artifacts : null);
    const note = messageNote(m.error_json);
    if (note) box.append(note);
  }
  return host;
}

async function openChat(id) {
  const generation = ++openGeneration;
  const current = () => openGeneration === generation;
  const switched = chatId !== id;
  let messages;
  try {
    ({ messages } = await api(`/v1/messages?chat_id=${id}`));
  } catch (err) {
    // The pane that is already on screen is the last thing known to be true.
    // Keep it and say the refresh failed; never replace it with nothing.
    if (current()) notice('Could not refresh this conversation.', 'error', err.message);
    return;
  }
  if (!current()) return;

  const nextSources = [...new Map(messages.flatMap(message =>
    message.role === 'user' ? (message.attachments || []) : [])
    .map(source => [source.attachment_id, source])).values()];

  let replacement;
  try {
    replacement = buildThread(messages);
  } catch (err) {
    if (current()) notice('Could not display this conversation.', 'error', err.message);
    return;
  }
  if (!current()) return;
  if (switched) {
    saveDraftSoon(true);
    chatId = id;
    publishSlot();
    loadDraft(id);
    loadStaged();
    renderSkill();
  }
  availableSources = nextSources;
  activeJob = null;
  streamBox = null;
  lastSequence = 0;
  pendingEvents = new Map();
  const thread = $('thread');
  thread.replaceChildren(replacement);
  // Only a real switch returns to the latest turn. A refresh of the chat
  // already on screen leaves the reader where they were.
  if (switched) following = true;
  maybeFollow();

  // Restart reconciliation is visible here: a job that was interrupted keeps
  // its record, and its conversation still loads. Everything from here is the
  // technical rail: a failure below leaves the conversation readable.
  let jobs;
  try {
    ({ jobs } = await api(`/v1/jobs?chat_id=${id}`));
  } catch (err) {
    if (current()) console.error('job history unavailable:', err.message);
    return;
  }
  if (!current()) return;
  const last = jobs[0];
  if (last) {
    jobState = last.state;
    renderLife(last.state);
    // Replay the recorded events so the rail shows what actually happened
    // rather than looking as though nothing did.
    $('events').replaceChildren();
    deltaCount = 0; deltaChars = 0;
    const detail = await api(`/v1/job?job_id=${last.job_id}`).catch(() => null);
    if (!current()) return;
    if (detail) for (const ev of detail.events) pushEvent(ev);
    lastSequence = detail?.events.at(-1)?.sequence || 0;
    const attempt = detail?.attempts.at(-1);
    if (attempt?.output_text && !messages.some((m) =>
      m.job_id === last.job_id && m.role === 'assistant')) {
      streamBox = turn('assistant', attempt.output_text);
    }
    activeJob = last.job_id;
    jobState = detail?.job.state || last.state;
    renderLife(jobState);
    setJobChip(jobState);
    // Reopening an active conversation restores Stop, because the job is still
    // running on this computer whether or not this window was watching it.
    setActive(jobState);
    refreshAttempt();
    replayEvents();
  } else {
    renderLife(null);
    setJobChip(null);
    setActive(null);
    $('events').replaceChildren();
    $('attempt-kv').replaceChildren();
  }
  loadChats();
}

async function send(text, { draftText = null } = {}) {
  const sourceId = chatId, version = draftVersion;
  const sourceSlot = currentSlot();
  if (busySlots.has(sourceSlot)) throw new Error('Wait for the file selection to finish.');
  if (!stagedRevision || stagedSlot !== sourceSlot) {
    await loadStaged();
    throw new Error('Review the refreshed file selection before sending.');
  }
  const revision = stagedRevision;
  const selected = staged.map(file => file.attachment_id);
  const skill = selectedSkill();
  const skillRevision = skillRevisionByChat.get(sourceSlot) || 0;
  const sentFormat = outputFormat, sentWorkflow = docWorkflow;
  const reused = [...(reusedByChat.get(sourceSlot) || [])];
  const reuseRevision = reuseRevisionByChat.get(sourceSlot) || 0;
  await saveDraftSoon(true);             // no delayed old save may follow acceptance
  let targetId = sourceId;
  if (!targetId) {
    const { chat_id } = await api('/v1/chats', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: text.slice(0, 60) }),
    });
    targetId = chat_id;
  }
  const receipt = await api('/v1/messages', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id: targetId, text,
      draft_id: sourceSlot, draft_text: draftText ?? text,
      attachment_ids: selected, slot_revision: revision,
      // The chosen skill is submitted with the request and stored on the job.
      // It is not left as state only this page knows about. The document
      // choices travel the same way, and only when they apply.
      skill_id: skill ? skill.id : undefined,
      output_format: skill?.id === 'write-document' ? sentFormat : undefined,
      doc_workflow: skill?.id === 'write-document' ? sentWorkflow : undefined,
      reuse_source_ids: reused.map(source => source.attachment_id) }),
  }).catch(async err => {
    if (err.response?.state === 'failed' && err.response.message_id) return err.response;
    if (currentSlot() === sourceSlot) loadStaged();
    throw err;
  });
  if (!receipt.job_id || !receipt.message_id || receipt.chat_id !== targetId
      || receipt.slot !== sourceSlot || receipt.slot_revision !== revision
      || JSON.stringify(receipt.attachment_ids) !== JSON.stringify(selected)
      || JSON.stringify(receipt.reuse_source_ids) !== JSON.stringify(reused.map(f => f.attachment_id))) {
    if (currentSlot() === sourceSlot) loadStaged();
    throw new Error('Request status unknown. Check saved messages before retrying.');
  }
  if (receipt.state === 'failed') notice('Request saved. The reply could not start.', 'error');
  if (currentSlot() === sourceSlot) {
    ++slotGeneration;
    stagedRevision = null;
    staged = staged.filter(f => !receipt.attachment_ids.includes(f.attachment_id));
  }
  if ((skillRevisionByChat.get(sourceSlot) || 0) === skillRevision) {
    skillByChat.delete(sourceSlot);
    if (currentSlot() === sourceSlot) { renderSkill(); renderModelPill(); }
  }
  if ((reuseRevisionByChat.get(sourceSlot) || 0) === reuseRevision)
    reusedByChat.delete(sourceSlot);
  if (chatId !== sourceId || (sourceId === null && (draftVersion !== version || staged.length))) {
    if (currentSlot() === sourceSlot) loadStaged();
    loadChats();
    return;
  }
  // A newer skill choice belongs to the chat this draft is becoming.
  if (sourceId === null) {
    const nextSkill = skillByChat.get(sourceSlot);
    if (nextSkill) skillByChat.set(targetId, nextSkill);
    skillByChat.delete(sourceSlot);
    skillRevisionByChat.set(targetId, skillRevisionByChat.get(sourceSlot) || 0);
  }
  if (draftText !== null && draftVersion === version && $('input').value === draftText) {
    $('input').value = '';
    ++draftVersion;
    autogrow($('input'));
    if ($('draft-mark')) $('draft-mark').hidden = true;
  }
  // The selection was made against the draft slot and is bound to the request
  // the coordinator just accepted; move any local record with it.
  const sentFiles = receipt.attachment_ids.length;
  renderStaged();
  chatId = targetId;
  publishSlot();
  loadStaged();
  renderSkill();
  renderModelPill();
  // Read persisted messages/output after acceptance; generation may already
  // have emitted events before the POST response reached this browser.
  await openChat(chatId);
  refreshContext();
  if (sentFiles && chatId === targetId && !receipt.error) {
    notice(`${sentFiles} file${sentFiles === 1 ? '' : 's'} went with your request.`,
           skill ? 'ok' : 'warn',
           skill
             ? `${skill.name} reads only the files sent with this request.`
             : 'Plain Chat reads only the files sent with this request on this '
               + 'computer, and tells you if any file could not be read.');
  }
}

function newChat() {
  ++openGeneration;
  saveDraftSoon(true);
  chatId = null; activeJob = null;
  streamBox = null; jobState = null; lastSequence = 0;
  pendingEvents = new Map();
  availableSources = [];
  publishSlot();
  setActive(null);
  setJobChip(null);
  $('attempt-kv').replaceChildren();
  $('thread').replaceChildren();
  $('events').replaceChildren();
  deltaCount = 0; deltaChars = 0;
  renderLife(null);
  turn('assistant', 'New conversation. Ask a question below to start.', null, true);
  loadDraft(null);
  loadStaged();
  renderSkill();
}

/* ---------------------------------------------------------------- Code --- */

/* The Code surface. Enforcement lives in the coordinator: this file sends an
 * opaque repository id, validated relative paths, a request in words, a mode
 * from a fixed list, and an approval id plus yes/no. It never sends a
 * filesystem path, a digest, an approved flag or replacement content, and it
 * never decides whether something is allowed. */

let codeState = null;
let repoFiles = [];
let selectedPaths = new Set();
let proposing = false;
/* Only the newest activation may commit, and only for the repository it was
 * started for. Chat learned this lesson first; Code needs the same guard,
 * because a late file list from one project must never appear under another. */
let codeGeneration = 0;
let activeRepo = null;

const nativeBridge = () => (window.pywebview && window.pywebview.api) || null;

function codeApi(path, body) {
  return api(path, body === undefined ? undefined : {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
}

/* Switching, connecting or reconnecting a project starts from nothing: a
 * selection made in one folder must never be submitted against another, even
 * when both contain a file of the same name. */
function resetRepositoryState() {
  selectedPaths = new Set();
  repoFiles = [];
  // The open file belonged to the project being left. Keeping it on screen
  // would show one project's file above another project's work.
  if (typeof closeViewer === 'function') closeViewer(false);
  // Results belong to the folder they came from. A diff or an approval from
  // the previous project must not sit above the new one's composer.
  if (typeof clearCodeResults === 'function') clearCodeResults();
  if ($('code-context')) {
    $('code-context').replaceChildren();
    $('code-context').hidden = true;
  }
}

/* `skipFiles` matters after an approved listing: the files have just been
 * fetched with that one-shot approval, and asking again without one would
 * raise a fresh approval card and throw the answer away. */
async function loadCodeState(repoId, { reset = false, skipFiles = false } = {}) {
  if (!codeConversation) return codeState;
  const generation = ++codeGeneration;
  if (reset) resetRepositoryState();
  const parts = [];
  if (repoId) parts.push(`repo_id=${encodeURIComponent(repoId)}`);
  // Scoped, so a fresh conversation never inherits the project's last
  // proposal and a refresh cannot cross conversations.
  if (codeConversation) {
    parts.push(`conversation_id=${encodeURIComponent(codeConversation)}`);
  }
  const query = parts.length ? `?${parts.join('&')}` : '';
  let next;
  try {
    next = await api(`/v1/code/state${query}`);
  } catch (err) {
    if (codeGeneration === generation) {
      notice('Code could not be refreshed.', 'error', err.message);
    }
    return codeState;
  }
  if (codeGeneration !== generation) return codeState;
  if (next.active !== activeRepo) {
    // The coordinator chose a different project than the one on screen.
    resetRepositoryState();
    activeRepo = next.active;
  }
  codeState = next;

  // Awaited, not fired and forgotten: the listing can need approval, and that
  // approval has to reach the same render as the rest of the state.
  if (codeState.active && !skipFiles) {
    const listing = await loadRepoFiles(codeState.active, generation);
    if (codeGeneration !== generation) return codeState;
    if (listing && listing.needs_approval) {
      const known = new Set(codeState.pending_approvals.map((a) => a.approval_id));
      if (!known.has(listing.needs_approval.approval_id)) {
        codeState.pending_approvals = [...codeState.pending_approvals,
                                       listing.needs_approval];
      }
    }
  }
  renderCode();
  return codeState;
}

async function connectRepository() {
  const bridge = nativeBridge();
  if (!bridge || !bridge.choose_repository) {
    notice('Connecting a folder needs the Refinix application.', 'warn',
           'The native folder picker is only available in the desktop app. '
           + 'There is deliberately no box to type a path into.');
    return;
  }
  let result;
  try {
    result = await bridge.choose_repository();
  } catch (err) {
    notice('The folder picker could not be opened.', 'error', err.message);
    return;
  }
  if (!result || result.cancelled) return;
  if (result.error) {
    notice('That folder was not connected.', 'error', result.error);
    return;
  }
  // A newly connected folder is a repository change like any other.
  await activateRepository(result.repository.repo_id);
}

async function persistCodeContext(repoId, openPath = null) {
  if (!codeConversation) return null;
  const updated = await codeApi('/v1/code/conversation/context', {
    conversation_id: codeConversation,
    repo_id: repoId || undefined,
    open_path: openPath || undefined,
  });
  const index = codeConversations.findIndex((c) => c.chat_id === codeConversation);
  if (index >= 0) codeConversations[index] = updated;
  renderConversationHead();
  return updated;
}

async function activateRepository(repoId) {
  try {
    await persistCodeContext(repoId, null);
  } catch (err) {
    notice('That conversation could not switch projects.', 'error', err.message);
    return;
  }
  await loadCodeState(repoId, { reset: true });
}

/* Returns the response so the caller can render a listing approval with the
 * rest of the state. Commits nothing once a newer activation has started. */
async function loadRepoFiles(repoId, generation, approvalId) {
  const parts = [`repo_id=${encodeURIComponent(repoId)}`,
                 `conversation_id=${encodeURIComponent(codeConversation)}`];
  if (approvalId) parts.push(`approval_id=${encodeURIComponent(approvalId)}`);
  const query = `?${parts.join('&')}`;
  let body;
  try {
    body = await api(`/v1/code/files${query}`);
  } catch (err) {
    if (codeGeneration !== generation) return null;
    repoFiles = [];
    notice('The file list could not be read.', 'error', err.message);
    return null;
  }
  if (codeGeneration !== generation || repoId !== activeRepo) return null;
  repoFiles = body.needs_approval ? [] : (body.files || []);
  return body;
}

/* Access lives in the composer now, as one pill beside `+`. The large Access
 * mode card is gone: a permanent panel restating the same three choices took
 * the work area and told the reader nothing they had not already chosen. */
const MODE_LABELS = {
  ask: 'Ask for approval',
  partial: 'Approve for me',
  full: 'Full access',
};

let modeMenu = null;

function activeRepository() {
  if (!codeState) return null;
  return codeState.repositories.find((r) => r.repo_id === codeState.active) || null;
}

function renderModePill() {
  const pill = $('mode-pill');
  if (!pill || !codeState) return;
  const repo = activeRepository();
  pill.hidden = !repo;
  if (!repo) return;
  const label = MODE_LABELS[repo.mode] || repo.mode;
  $('mode-name').textContent = label;
  pill.dataset.mode = repo.mode;
  pill.setAttribute('aria-label', `Access: ${label}. Change it.`);
}

function closeModeMenu(returnFocus) {
  if (!modeMenu) return;
  modeMenu.remove();
  modeMenu = null;
  const pill = $('mode-pill');
  if (pill) {
    pill.setAttribute('aria-expanded', 'false');
    if (returnFocus) pill.focus();
  }
}

function openModeMenu() {
  closeModeMenu(false);
  const pill = $('mode-pill');
  const repo = activeRepository();
  if (!pill || !repo) return;
  const menu = document.createElement('div');
  menu.className = 'plus-menu mode-menu';
  menu.setAttribute('role', 'menu');
  for (const mode of codeState.modes) {
    const button = document.createElement('button');
    button.type = 'button';
    button.setAttribute('role', 'menuitemradio');
    button.setAttribute('aria-checked', String(repo.mode === mode.id));
    const glyph = document.createElement('span');
    glyph.textContent = repo.mode === mode.id ? '✓' : '';
    const text = document.createElement('span');
    const name = document.createElement('span');
    name.className = 'm-name';
    // Codex-style words for the same enforced backend modes; the ids are
    // unchanged, so nothing about what is allowed moves with the label.
    name.textContent = MODE_LABELS[mode.id] || mode.label;
    const sub = document.createElement('span');
    sub.className = 'm-sub';
    sub.textContent = mode.summary;
    text.append(name, sub);
    button.append(glyph, text);
    button.onclick = () => { closeModeMenu(true); changeMode(mode); };
    menu.append(button);
  }
  document.body.append(menu);
  const rect = pill.getBoundingClientRect();
  const height = menu.getBoundingClientRect().height;
  menu.style.left = `${Math.round(Math.max(8, rect.left))}px`;
  menu.style.top = `${Math.round(Math.max(8, rect.top - height - 6))}px`;
  modeMenu = menu;
  pill.setAttribute('aria-expanded', 'true');
  menu.querySelector('button').focus();
}

async function changeMode(mode) {
  if (!codeState?.active) return;
  if (mode.confirm) {
    const yes = await confirmDialog(
      'Turn on Full access for this folder?',
      // The coordinator's own sentence, so the warning cannot drift from the
      // policy it describes. It names the sandbox tests that do not run on
      // this device, which is the part a person most needs to have read.
      (mode.confirm_note ? `${mode.confirm_note} ` : '')
      + 'It still cannot run commands, use Git, install anything, create or '
      + 'delete files, or work outside this folder.',
      'Turn on Full access');
    if (!yes) return;
  }
  try {
    await codeApi('/v1/code/mode', { repo_id: codeState.active, mode: mode.id });
  } catch (err) {
    notice('That mode could not be set.', 'error', err.message);
    return;
  }
  // Nothing is shown as active until the coordinator confirms it persisted.
  await loadCodeState(codeState.active);
}

/* Results are turns, not panels. Each one carries its own diff, its own
 * approval and its own outcome, so the information the dashboard used to hold
 * is still here — attached to the operation it describes. */
function codeTurn(build) {
  const article = document.createElement('article');
  article.className = 'turn turn-agent';
  build(article);
  const thread = $('thread');
  if (thread) {
    thread.append(article);
    if (following) thread.scrollTop = thread.scrollHeight;
  }
  return article;
}

function approvalCard(approval) {
  const card = document.createElement('section');
  card.className = 'card approval-card';
  const head = document.createElement('div');
  head.className = 'card-head';
  const title = document.createElement('h2');
  title.textContent = {
    'canonical.write': 'Approve this change?',
    'repo.list': 'Approve listing this project\u2019s files?',
  }[approval.action] || 'Approve reading these files?';
  const chip = document.createElement('span');
  chip.className = 'chip chip-caution';
  chip.textContent = 'waiting for you';
  head.append(title, chip);
  card.append(head);

  const facts = document.createElement('dl');
  facts.className = 'facts';
  // A malformed approval must not take the whole panel down with it; the
  // fields it does carry are still worth showing.
  const detail = approval.detail || {};
  const rows = [
    ['Project', detail.repo_name || '—'],
    ['Files', (detail.paths || []).join(', ') || approval.target],
    ['Expires', approval.expires_at],
  ];
  for (const [k, v] of rows) {
    const div = document.createElement('div');
    const dt = document.createElement('dt'); dt.textContent = k;
    const dd = document.createElement('dd'); dd.textContent = v;
    div.append(dt, dd);
    facts.append(div);
  }
  card.append(facts);

  const actions = document.createElement('div');
  actions.className = 'card-actions';
  const approve = document.createElement('button');
  approve.className = 'btn btn-primary';
  approve.textContent = 'Approve';
  approve.onclick = () => decideApproval(approval, true);
  const deny = document.createElement('button');
  deny.className = 'btn btn-stop';
  deny.textContent = 'Deny';
  deny.onclick = () => decideApproval(approval, false);
  actions.append(approve, deny);
  card.append(actions);
  return card;
}

async function decideApproval(approval, approved) {
  const viewTarget = approval.action === 'repo.view' ? {
    repo_id: approval.repo_id,
    path: (approval.detail?.paths || [])[0] || approval.target,
  } : null;
  if (approved && approval.action === 'repo.view'
      && (!viewTarget.repo_id || !viewTarget.path)) {
    notice('That file approval is incomplete.', 'error',
           'Open the file again; this approval was not consumed.');
    return;
  }
  try {
    await codeApi('/v1/code/decision', {
      approval_id: approval.approval_id, approved,
      conversation_id: approval.conversation_id || codeConversation || undefined,
    });
  } catch (err) {
    notice('That decision could not be recorded.', 'error', err.message);
    return;
  }
  if (!approved) {
    notice(approval.action === 'canonical.write'
      ? 'Nothing was written.' : 'No file was read.', 'warn',
      'A denied request stays denied.');
    await loadCodeState(codeState.active);
    return;
  }
  // An approved decision is carried out by repeating THAT operation with the
  // approval id. The coordinator matches action and digest, so retrying the
  // wrong operation would simply fail — each action returns to its own path.
  if (approval.action === 'canonical.write') {
    await applyProposal(approval.proposal_id || (approval.detail || {}).proposal_id
      || codeState?.proposal?.proposal_id, approval.approval_id);
    return;
  }
  if (approval.action === 'repo.view') {
    // Reopen the exact file this approval was raised for. Falling through to
    // proposeChange here asked the model to change a file the person only
    // wanted to look at.
    await openFileInViewer(viewTarget.repo_id, viewTarget.path,
                           approval.approval_id);
    await loadCodeState(codeState.active, { skipFiles: true });
    return;
  }
  if (approval.action === 'repo.list') {
    const generation = ++codeGeneration;
    const listing = await loadRepoFiles(codeState.active, generation,
                                        approval.approval_id);
    // Refresh the rest of the state, but keep the listing this approval just
    // bought: re-requesting it would only raise another approval.
    await loadCodeState(activeRepo, { skipFiles: !!(listing && listing.files) });
    return;
  }
  await proposeChange(approval.approval_id);
}

function codeAttemptDetails(attempt) {
  const details = document.createElement('details');
  details.className = 'quiet';
  const summary = document.createElement('summary');
  summary.className = 'lbl';
  summary.textContent = 'Generation details';
  const values = document.createElement('dl');
  values.className = 'kv';
  const metrics = attempt?.metrics || {};
  kv(values, [
    ['state', attempt?.state, 'not recorded'],
    ['route reason', attempt?.route_reason, 'not recorded'],
    ['runtime ms', attempt?.runtime_ms, 'not measured'],
    ['stop reason', metrics.done_reason, 'not recorded'],
    ['output tokens', metrics.output_tokens ?? metrics.eval_count, 'not measured'],
    ['reply limit', metrics.output_token_limit, 'not recorded'],
    ['limit reached', metrics.limit_reason?.replace(/_/g, ' '), 'not reported'],
    ['detail', attempt?.error?.message || (metrics.done_reason === 'stop'
      ? 'Model finished normally' : null), 'not recorded'],
  ]);
  details.append(summary, values);
  return details;
}

function proposalCard(proposal) {
  const card = document.createElement('section');
  card.className = 'card';
  const head = document.createElement('div');
  head.className = 'card-head';
  const title = document.createElement('h2');
  title.textContent = 'Proposed change';
  const chip = document.createElement('span');
  chip.className = 'chip ' + (proposal.state === 'applied' ? 'chip-enforced'
    : proposal.state === 'proposed' ? 'chip-unknown' : 'chip-caution');
  chip.textContent = proposal.state.replace(/_/g, ' ');
  head.append(title, chip);
  card.append(head);

  const summary = document.createElement('p');
  summary.className = 'card-lead';
  summary.textContent = proposal.summary;    // model text, as a text node only
  card.append(summary);
  if (codeState?.attempt) card.append(codeAttemptDetails(codeState.attempt));

  if (!proposal.edits.length) {
    const none = document.createElement('p');
    none.className = 'lbl';
    none.textContent = 'The model proposed no file changes. Nothing was written.';
    card.append(none);
    return card;
  }

  for (const edit of proposal.edits) {
    const block = document.createElement('div');
    block.className = 'diff-block';
    const path = document.createElement('p');
    path.className = 'diff-path';
    path.textContent = edit.path;
    const state = document.createElement('span');
    state.className = 'lbl';
    state.textContent = edit.state === 'proposed' ? '' : ` — ${edit.state}`;
    if (edit.detail) state.textContent += `: ${edit.detail}`;
    path.append(state);
    const pre = document.createElement('pre');
    pre.className = 'diff';
    // The complete diff, never shortened, and inserted as text so model
    // output can never become markup.
    pre.textContent = edit.diff;
    block.append(path, pre);
    card.append(block);
  }

  const note = document.createElement('p');
  note.className = 'lbl';
  note.textContent = 'This diff is for you to review, and it shows everything '
    + 'Apply would write. A valid proposal shows the workflow ran; it is not '
    + 'evidence that the change is correct.';
  card.append(note);

  const local = codeState?.execution_target === 'this_device';
  if (local) {
    // Said before the buttons, in the coordinator's words. A local change was
    // never inside the Ubuntu sandbox and this line must never imply it was.
    const untested = document.createElement('p');
    untested.className = 'prose-note';
    untested.dataset.state = 'unvalidated';
    untested.textContent = codeState.validation_note
      || 'Not sandbox tested — local device mode';
    card.append(untested);
  }

  if (proposal.state === 'proposed') {
    const actions = document.createElement('div');
    actions.className = 'card-actions';
    const validation = codeState?.validation;
    const passed = !!(validation?.observed && validation?.passed
      && validation.patch_sha256 === proposal.digest);
    const sandbox = codeState?.local_sandbox;
    const localPassed = local && !!validation?.matches;
    const localFailed = local && validation && !validation.matches;
    const action = document.createElement('button');
    action.className = 'btn btn-primary';
    // A local change is applied after review here; a distributed one still
    // has to come back from the sandbox first. After a local sandbox run the
    // label says which Apply this is, and a failed run is never applied by
    // the ordinary button.
    action.textContent = localPassed ? 'Apply (sandbox passed)'
      : localFailed ? 'Apply without the sandbox…'
      : local ? 'Accept and apply'
      : passed ? 'Apply this change' : 'Validate in sandbox';
    action.onclick = () => {
      if (localFailed) return applyAfterFailedValidation(proposal, validation);
      if (localPassed) return applyProposal(proposal.proposal_id, null, 'sandbox_validated');
      return (local || passed) ? applyProposal(proposal.proposal_id, null)
        : validateProposal(proposal.proposal_id);
    };
    actions.append(action);
    if (local && sandbox?.available && !validation) {
      const check = document.createElement('button');
      check.className = 'btn';
      check.textContent = sandbox.qualification === 'provisional'
        ? 'Validate in sandbox (provisional)' : 'Validate in sandbox';
      check.title = sandbox.detail || '';
      check.onclick = () => validateProposal(proposal.proposal_id);
      actions.append(check);
    }
    const reject = document.createElement('button');
    reject.className = 'btn';
    reject.textContent = 'Reject';
    reject.onclick = () => rejectProposal(proposal.proposal_id);
    actions.append(reject);
    if (validation) {
      const result = document.createElement('span');
      result.className = 'lbl';
      const where = local ? `This computer's sandbox (${validation.pod?.qualification
        || 'provisional'})` : 'Sandbox';
      result.textContent = (local ? localPassed : passed)
        ? `${where} passed ${validation.tests_run} test(s).`
        : `${where} did not pass${validation.detail ? `: ${validation.detail}` : '.'}`;
      actions.append(result);
    }
    card.append(actions);
  }

  // Also after a partial apply: some files really did change, and those are
  // exactly the ones a person needs to be able to put back.
  if (['applied', 'partially_applied'].includes(proposal.state)
      && codeState?.can_undo) {
    const actions = document.createElement('div');
    actions.className = 'card-actions';
    const undo = document.createElement('button');
    undo.className = 'btn';
    undo.textContent = 'Undo this change';
    undo.onclick = () => undoProposal(proposal.proposal_id);
    actions.append(undo);
    const note = document.createElement('span');
    note.className = 'lbl';
    note.textContent = 'Restores the files Refinix replaced, if nothing else '
      + 'has changed them since.';
    actions.append(note);
    card.append(actions);
  }
  return card;
}

/* Reject writes nothing and leaves the open file exactly as it is. */
async function rejectProposal(proposalId) {
  try {
    await codeApi('/v1/code/reject', {
      repo_id: codeState.active, proposal_id: proposalId,
      conversation_id: codeConversation });
  } catch (err) {
    notice('That change could not be rejected.', 'error', err.message);
    return;
  }
  await loadCodeState(codeState.active, { skipFiles: true });
}

async function undoProposal(proposalId) {
  let result;
  try {
    result = await codeApi('/v1/code/undo', {
      repo_id: codeState.active, proposal_id: proposalId,
      conversation_id: codeConversation });
  } catch (err) {
    // A failed Undo leaves everything on screen. Blanking the conversation or
    // the file because one request failed would lose the person's place.
    notice('That change could not be undone.', 'error', err.message);
    return;
  }
  const stale = (result.files || []).filter((f) => f.state === 'rejected_stale');
  if (stale.length) {
    notice('Some files changed after Refinix wrote them and were left alone.',
           'warn', stale.map((f) => f.path).join(', '));
  }
  await loadCodeState(codeState.active, { skipFiles: true });
  await refreshOpenFile();
}

/* After a write, the centre column is re-read from disk rather than being
 * shown the proposed text: what is on screen must be what is in the file. */
async function refreshOpenFile() {
  if (!openFile) return;
  const { repo_id: repoId, path } = openFile;
  const generation = codeGeneration;
  const conversation = codeConversation;
  const token = ++viewerToken;
  const current = () => viewerToken === token && generation === codeGeneration
    && conversation === codeConversation && openFile?.repo_id === repoId
    && openFile.path === path;
  try {
    const file = await api(`/v1/code/view?repo_id=${encodeURIComponent(repoId)}`
                           + `&path=${encodeURIComponent(path)}`
                           + `&conversation_id=${encodeURIComponent(codeConversation)}`);
    if (!current() || file.path !== path || file.repo_id !== repoId) return;
    if (file.lines) {
      openFile = { repo_id: repoId, ...file };
      paintFile(file.lines);
    }
  } catch (err) {
    if (!current()) return;
    // Keep the last known content and say so. An empty viewer would read as
    // "the file is gone", which is a worse lie than a stale view.
    notice('The open file could not be re-read; showing the last version '
           + 'Refinix loaded.', 'warn', err.message);
  }
}

/* The audit is reference material, so it sits under Details rather than
 * occupying the work area. */
function renderAudit(rows) {
  const list = $('audit-list');
  if (!list) return;
  list.replaceChildren();
  for (const row of rows.slice(0, 20)) {
    const li = document.createElement('li');
    const text = document.createElement('span');
    const name = document.createElement('span');
    name.className = 'c-name';
    name.textContent = row.action;
    const detail = document.createElement('span');
    detail.className = 'c-detail';
    const legacy = row.action === 'code.apply_mode' && row.outcome === 'applied'
      && !row.detail.operation_id;
    detail.textContent = [row.detail.mode, row.detail.path, row.detail.target, row.detail.reason]
      .filter(Boolean).join(' — ') || row.occurred_at;
    text.append(name, detail);
    const chip = document.createElement('span');
    const outcome = legacy ? 'legacy_selection' : row.outcome;
    chip.className = 'chip ' + ({
      applied: 'chip-enforced', approved: 'chip-enforced',
      allowed_automatically: 'chip-observed', awaiting_approval: 'chip-caution',
      denied: 'chip-fault', expired: 'chip-fault', rejected_stale: 'chip-fault',
      failed: 'chip-fault',
    }[outcome] || 'chip-unknown');
    chip.textContent = outcome.replace(/_/g, ' ');
    li.append(text, chip);
    list.append(li);
  }
}

function renderUnavailable(rows) {
  const list = $('unavailable-list');
  if (!list) return;
  list.replaceChildren();
  for (const row of rows) {
    const li = document.createElement('li');
    const text = document.createElement('span');
    text.className = 'c-detail';
    text.textContent = row.detail;
    li.append(text);
    list.append(li);
  }
}

function renderCode() {
  if (!codeState || !$('code-composer')) return;
  // One answer for the whole surface. Where the coordinator cannot keep a
  // folder bounded, nothing here is offered — not even a connect button that
  // would fail.
  const usable = codeState.code_supported !== false;
  const repo = activeRepository();
  const connected = usable && !!repo;

  const chooser = $('connect-btn');
  chooser.disabled = !usable;
  $('project-name').textContent = repo ? repo.name : 'Choose project';
  chooser.dataset.connected = String(!!repo);
  $('switch-btn').hidden = !repo;
  $('composer-box').hidden = !connected;
  $('plus-btn').disabled = !connected;
  renderModePill();

  renderExplorer();

  renderAudit(codeState.audit || []);
  renderUnavailable(codeState.unavailable || []);
  renderCodeContext();

  const intro = $('intro');
  if (intro) intro.hidden = connected;
  if (codeState.platform_note) {
    showCodeResult((article) => {
      const warn = document.createElement('p');
      warn.className = 'warn-line';
      warn.textContent = codeState.platform_note;
      article.append(warn);
    }, 'platform');
  }
  // Approvals appear where the work paused, and a proposal arrives as a result.
  for (const approval of codeState.pending_approvals || []) {
    showCodeResult((article) => article.append(approvalCard(approval)),
                   `approval:${approval.approval_id}`);
  }
  if (codeState.proposal) {
    showCodeResult((article) => article.append(proposalCard(codeState.proposal)),
                   `proposal:${codeState.proposal.proposal_id}:${codeState.proposal.state}:`
                   + `${codeState.validation?.validation_id || 'unvalidated'}`);
  } else if (codeState.attempt) {
    const attempt = codeState.attempt;
    showCodeResult((article) => article.append(codeAttemptDetails(attempt)),
                   `attempt:${attempt.attempt_id}:${attempt.state}:`
                   + `${attempt.runtime_ms ?? 'unmeasured'}`);
  }
}

/* Results accumulate like a conversation, but the same result is not appended
 * twice when the state is polled again. */
const shownResults = new Set();

function showCodeResult(build, key) {
  if (key) {
    if (shownResults.has(key)) return null;
    shownResults.add(key);
  }
  return codeTurn(build);
}

function clearCodeResults() {
  shownResults.clear();
  const thread = $('thread');
  if (!thread) return;
  const intro = $('intro');
  thread.replaceChildren(...(intro ? [intro] : []));
}

/* The selected files live in the composer, as chips beside `+`. Connecting a
 * folder never grants a whole-repository read: the selection stays explicit. */
function renderCodeContext() {
  const host = $('code-context');
  if (!host) return;
  const chosen = repoFiles.filter((f) => selectedPaths.has(f.path));
  host.replaceChildren(...chosen.map((file) => {
    const li = document.createElement('li');
    li.className = 'attachment';
    li.append(icon('code'));
    const name = document.createElement('span');
    name.className = 'a-name';
    name.textContent = file.path;
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'a-remove';
    remove.textContent = '×';
    remove.setAttribute('aria-label', `Remove ${file.path}`);
    remove.onclick = () => {
      selectedPaths.delete(file.path);
      renderCodeContext();
    };
    li.append(name, remove);
    return li;
  }));
  host.hidden = chosen.length === 0;
  renderSelectionHint();
  autogrow($('code-input'));
}

/* `+` opens the bounded file picker for this project. */
function openFileMenu() {
  closePlusMenu();
  const button = $('plus-btn');
  const menu = document.createElement('div');
  menu.className = 'plus-menu file-menu';
  menu.setAttribute('role', 'menu');

  const label = document.createElement('p');
  label.className = 'menu-label';
  label.textContent = `Files in this project (${repoFiles.length})`;
  menu.append(label);

  const filter = document.createElement('input');
  filter.className = 'chat-search';
  filter.type = 'search';
  filter.placeholder = 'Filter files';
  filter.setAttribute('aria-label', 'Filter files');
  menu.append(filter);

  const rows = document.createElement('div');
  rows.className = 'file-list';
  menu.append(rows);

  const draw = () => {
    const needle = filter.value.toLowerCase();
    rows.replaceChildren();
    const shown = repoFiles.filter((f) => !needle
      || f.path.toLowerCase().includes(needle)).slice(0, 300);
    if (!shown.length) {
      const empty = document.createElement('p');
      empty.className = 'lbl';
      empty.textContent = repoFiles.length
        ? 'No file matches that.'
        : 'No readable text files, or reading needs approval.';
      rows.append(empty);
      return;
    }
    for (const file of shown) {
      const row = document.createElement('label');
      row.className = 'file-row';
      const box = document.createElement('input');
      box.type = 'checkbox';
      box.checked = selectedPaths.has(file.path);
      box.addEventListener('change', () => {
        if (box.checked) selectedPaths.add(file.path);
        else selectedPaths.delete(file.path);
        renderCodeContext();
      });
      const name = document.createElement('span');
      name.className = 'file-path';
      name.textContent = file.path;
      row.append(box, name);
      rows.append(row);
    }
  };
  filter.addEventListener('input', draw);
  draw();

  document.body.append(menu);
  const rect = button.getBoundingClientRect();
  const height = menu.getBoundingClientRect().height;
  menu.style.left = `${Math.round(Math.max(8, rect.left))}px`;
  menu.style.top = `${Math.round(Math.max(8, rect.top - height - 6))}px`;
  plusMenu = menu;
  button.setAttribute('aria-expanded', 'true');
  filter.focus();
}

function renderSelectionHint() {
  const hint = $('selection-hint');
  if (!hint) return;
  hint.textContent = selectedPaths.size
    ? `${selectedPaths.size} file(s) selected`
    : 'No files selected';
  const send = $('code-send');
  if (send) send.disabled = proposing || !selectedPaths.size || !codeState?.active;
}

async function proposeChange(approvalId) {
  const input = $('code-input');
  const request = (input?.value || '').trim();
  if (!request || !codeState?.active) return;
  proposing = true;
  $('code-send').hidden = true;
  $('code-stop').hidden = false;
  setWorking(true);
  const status = $('code-status');
  status.hidden = false;
  status.textContent = 'Reading the selected files and asking the model on this computer…';
  try {
    const body = await codeApi('/v1/code/propose', {
      repo_id: codeState.active, request, paths: [...selectedPaths],
      approval_id: approvalId || undefined,
      // The request belongs to one Code conversation, so its job, proposal
      // and approval cannot surface under a different one.
      conversation_id: codeConversation || undefined,
      // Where this runs is chosen, never inferred. "The worker did not answer"
      // is not permission to write to someone's files without the sandbox.
      execution_target: executionTarget,
    });
    status.hidden = true;
    if (body.needs_approval) {
      notice('Refinix needs your approval before reading those files.', 'warn',
             'Nothing has been read or sent to the model yet.');
    }
  } catch (err) {
    status.hidden = false;
    status.textContent = err.message;
  } finally {
    proposing = false;
    $('code-send').hidden = false;
    $('code-stop').hidden = true;
    setWorking(false);
    await loadCodeState(activeRepo);
  }
}

async function applyProposal(proposalId, approvalId, mode) {
  if (!proposalId || !codeState?.active) return;
  try {
    const body = await codeApi('/v1/code/apply', {
      repo_id: codeState.active, proposal_id: proposalId,
      approval_id: approvalId || undefined,
      conversation_id: codeConversation,
      mode: mode || undefined,
    });
    if (body.needs_approval) {
      notice('Refinix needs your approval before writing.', 'warn',
             'The file on disk has not changed.');
    } else if (body.state === 'applied') {
      notice(`${body.applied} file(s) updated.`, 'warn', body.atomicity);
    } else {
      notice(`${body.applied} of ${body.total} file(s) updated.`, 'error',
             body.results.filter((r) => r.state !== 'applied')
               .map((r) => `${r.path}: ${r.detail}`).join(' • '));
    }
  } catch (err) {
    // The conversation and the open file stay exactly as they were: a refused
    // or failed write changed nothing, and the screen should say so by not
    // changing either.
    notice('That change was not applied.', 'error', err.message);
  }
  await loadCodeState(activeRepo);
  // Re-read from disk, so the centre column shows the file rather than the
  // text that was proposed for it.
  await refreshOpenFile();
}

/* After a failed sandbox run, applying is its own explicit, recorded choice,
   and the failure stays attached to the change. */
async function applyAfterFailedValidation(proposal, validation) {
  const why = validation.detail || 'the sandbox did not pass this change';
  const ok = window.confirm('Apply without the sandbox?\n\nThe sandbox did not pass this '
    + `change: ${why}.\n\nRefinix will still back up every file it replaces, and the `
    + 'failed result stays recorded with the change.');
  if (!ok) return;
  await applyProposal(proposal.proposal_id, null, 'unsandboxed');
}

async function validateProposal(proposalId) {
  if (!proposalId || !codeState?.active) return;
  try {
    const result = await codeApi('/v1/code/validate', {
      repo_id: codeState.active, proposal_id: proposalId,
      conversation_id: codeConversation,
    });
    notice(result.passed ? 'Sandbox validation passed.' : 'Sandbox validation failed.',
           result.passed ? 'warn' : 'error',
           result.passed ? `${result.tests_run} test(s) ran.`
                         : (result.detail || result.stderr || 'No passing result was recorded.'));
  } catch (err) {
    notice('Sandbox validation could not run.', 'error', err.message);
  }
  await loadCodeState(activeRepo);
}

function wireCode() {
  wireConversationControls();
  $('connect-btn').addEventListener('click', connectRepository);
  $('switch-btn').addEventListener('click', connectRepository);
  $('code-composer').onsubmit = (e) => { e.preventDefault(); proposeChange(null); };
  wireAutogrow($('code-input'));
  const modePill = $('mode-pill');
  if (modePill) {
    modePill.addEventListener('click', (e) => {
      e.stopPropagation();
      if (modeMenu) closeModeMenu(true);
      else openModeMenu();
    });
  }
  $('code-stop').addEventListener('click', () => {
    if (codeState?.active) {
      codeApi('/v1/code/cancel', { repo_id: codeState.active }).catch(() => {});
    }
  });
  $('code-input').addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && e.keyCode !== 229) {
      e.preventDefault();
      $('code-composer').requestSubmit();
    }
  });
  const pill = $('model-pill');
  if (pill) {
    pill.addEventListener('click', (e) => {
      e.stopPropagation();
      if (modelPopover) closeModelPopover(true);
      else openModelPopover();
    });
  }
  $('plus-btn').addEventListener('click', (e) => {
    e.stopPropagation();
    if (plusMenu) closePlusMenu();
    else openFileMenu();
  });
  initializeCode().catch((err) =>
    notice('Code could not load.', 'error', err.message));
}

/* ------------------------------------------------------------ Settings --- */

/* Cards, not tables. Every card shows state that was actually observed and
 * offers the action that state allows. Nothing here fabricates a percentage,
 * a progress bar, a connectivity claim or a security badge: a measurement that
 * does not exist stays unavailable. The raw readouts live under Advanced. */

function facts(target, rows) {
  if (!target) return;
  target.replaceChildren();
  for (const [key, value, note] of rows) {
    const div = document.createElement('div');
    const dt = document.createElement('dt');
    dt.textContent = key;
    div.append(dt, cell(value, note));
    target.append(div);
  }
}

function chip(target, text, kind) {
  if (!target) return;
  target.textContent = text;
  target.className = `chip chip-${kind}`;
}

function actions(target, list) {
  if (!target) return;
  target.replaceChildren();
  for (const item of list) {
    if (item.command) {
      const code = document.createElement('p');
      code.className = 'setup-command';
      code.textContent = item.command;
      target.append(code);
      continue;
    }
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'btn';
    button.textContent = item.label;
    button.onclick = item.run;
    target.append(button);
  }
}

let lastStatus = null;

/* The one line of readiness in the navigation, on every screen. */
function renderReadyLine(s) {
  const line = $('ready-line');
  if (!line) return;
  /* One typed answer from the coordinator: the specific cause and its fix,
   * never one sentence for several different problems. */
  if (s.readiness) {
    line.dataset.state = s.readiness.state === 'ok' ? 'ok'
      : s.readiness.state === 'failed' ? 'failed' : 'attention';
    line.textContent = s.readiness.message;
    line.title = s.readiness.detail || '';
    line.dataset.code = s.readiness.code;
    return;
  }
  // An older coordinator without typed readiness.
  const reachable = s.runtime.reachable;
  const available = s.model_available ?? s.model_installed;
  if (available && s.model_installed) {
    line.dataset.state = 'ok';
    line.textContent = 'Ready on this computer.';
  } else if (available) {
    line.dataset.state = 'ok';
    line.textContent = 'Ready through a paired worker.';
  } else if (!reachable) {
    line.dataset.state = 'failed';
    line.textContent = 'The AI engine is not answering. Open Settings.';
  } else if (!s.model_installed) {
    line.dataset.state = 'attention';
    line.textContent = 'The selected model is not eligible. Open Settings.';
  } else {
    line.dataset.state = 'attention';
    line.textContent = 'The selected model is unavailable for new work. Open Settings.';
  }
}

function renderComputerCard(s) {
  if (!$('c-computer-facts')) return;
  const shell = s.desktop || {};
  const running = shell.shell
    ? (shell.packaged ? 'The Refinix application started it'
      : 'The Refinix desktop window started it')
    : 'Started on its own, without the Refinix window';
  chip($('c-computer-chip'), 'running', 'enforced');
  $('c-computer-lead').textContent =
    'Refinix and everything it stores are on this computer. Its local address '
    + 'accepts connections from this computer only.';
  facts($('c-computer-facts'), [
    ['Coordinator', running],
    ['Local address', `127.0.0.1:${shell.port || (location.port || '—')}`],
    ['Where your data is kept', shell.state_folder, 'not reported by the window'],
    ['Conversations saved', Object.values(s.jobs_by_state).reduce((a, b) => a + b, 0) + ' request(s) recorded'],
    ['Repaired when it last started', `${s.repaired_on_start} unfinished request(s)`],
    // Never "available" in this build: the line names what this computer has
    // and what is still missing, so a tester sees the real state.
    ['Code sandbox', s.device?.code_validation?.detail, 'not checked'],
  ]);
  const list = [];
  if (window.pywebview && window.pywebview.api && window.pywebview.api.open_state_folder) {
    list.push({ label: 'Open the data folder',
                run: () => window.pywebview.api.open_state_folder() });
  }
  list.push({ label: 'Re-check now', run: () => loadStatus().catch(() => {}) });
  actions($('c-computer-actions'), list);
}

async function startOllama() {
  try {
    await postJson('/v1/runtime/ollama/start', {});
    notice('Ollama started.', 'ok', 'Refinix stops it when you quit, because it started it.');
  } catch (err) {
    notice('Ollama did not start.', 'error', err.message);
  }
  await loadStatus().catch(() => {});
}

function openLink(url) {
  // The desktop shell opens links in the system browser; a browser tab
  // opens them itself. Either way the person chose to go there.
  const bridge = nativeBridge();
  if (bridge?.open_url) bridge.open_url(url);
  else if (typeof window.open === 'function') window.open(url, '_blank', 'noopener');
}

function readinessActions(s) {
  const action = s.readiness && s.readiness.action;
  const list = [];
  if (action && action.kind === 'start_ollama') {
    list.push({ label: action.label, run: startOllama });
  } else if (action && action.kind === 'open_url') {
    list.push({ label: action.label, run: () => openLink(action.url) });
  } else if (action && action.kind === 'open_settings') {
    list.push({ label: action.label, run: () => {
      const card = document.getElementById(action.target || 'models');
      if (card) card.scrollIntoView({ behavior: 'smooth', block: 'start' });
      else location.href = '/control.html#' + (action.target || 'models');
    } });
  } else if (action && action.kind === 'open_setup') {
    list.push({ label: action.label, run: () => {
      const card = document.getElementById('setup');
      if (card) card.scrollIntoView({ behavior: 'smooth', block: 'start' });
      else location.href = '/control.html#setup';
    } });
  } else if (action && action.kind === 'reinstall') {
    list.push({ label: action.label, run: () => notice(
      'Repair Refinix', 'error',
      'Install the same or a newer Refinix package from a verified download, '
      + 'or restore it from the package you installed. Your conversations, '
      + 'settings and models are kept outside the application and are not '
      + 'changed by reinstalling.') });
  }
  list.push({ label: 'Check again', run: () => loadStatus().catch(() => {}) });
  return list;
}

// Names a person recognises, with the runtime that serves each one; the
// origin-qualified key stays in tooltips and requests, not in sentences.
function modelWords(s, key) {
  const row = (s.models || []).find((m) => modelKey(m) === key);
  if (!row) return key || null;
  return row.runtime_label ? `${modelLabel(row)} (${row.runtime_label})` : modelLabel(row);
}

function chatModelWords(s) {
  const choice = s.model_choices?.chat;
  const key = choice ? choice.key : s.model_configured;
  if (!key || choice?.refusal) return null;
  return `${choice && !choice.pinned ? 'Auto, now ' : ''}${modelWords(s, key)}`;
}

function installedModelWords(s) {
  const here = (s.models || []).filter((m) => m.installed
    && (m.locations || []).includes('this computer'));
  return here.length ? here.map((m) => modelWords(s, modelKey(m))).join(', ') : null;
}

function renderEngineCard(s) {
  if (!$('c-engine-facts')) return;
  const r = s.runtime;
  const target = $('c-engine-chip');
  const engine = s.engine || {};
  if (engine.mode === 'managed') {
    const ready = s.readiness || {};
    chip(target, ready.code === 'ready' ? 'ready'
      : ready.state === 'failed' ? 'needs repair' : 'needs attention',
      ready.code === 'ready' ? 'enforced' : ready.state === 'failed' ? 'fault' : 'caution');
    $('c-engine-lead').textContent = ready.code === 'ready'
      ? 'Refinix runs its own verified engine on this computer. Updates to other '
        + 'AI software installed here do not change it.'
      : `${ready.message || ''} ${ready.detail || ''}`.trim();
    facts($('c-engine-facts'), [
      ['Engine', engine.release ? `Refinix engine ${engine.release} (${engine.backend})` : null,
       'not part of this installation'],
      ['Integrity', engine.verified === true ? 'verified before every start'
        : (engine.problems || []).join('; ') || null, 'not verified'],
      ['Running now', engine.running ? `yes — ${engine.model || 'model loading'}` : 'no; starts on first use'],
      ['Model for Chat', chatModelWords(s), 'no installed model fits yet'],
      ['Installed models', installedModelWords(s), 'none yet'],
    ]);
    actions($('c-engine-actions'), readinessActions(s));
    return;
  }
  const list = [];
  if (!r.reachable) {
    chip(target, 'not answering', 'fault');
    $('c-engine-lead').textContent =
      'Chat needs the AI engine running on this computer. Refinix did not get '
      + 'an answer from it, and it will not install or download anything on its own.';
    list.push({ label: 'Try again', run: () => loadStatus().catch(() => {}) });
  } else if (!s.model_installed) {
    chip(target, 'model missing', 'caution');
    $('c-engine-lead').textContent =
      `The engine is running, but the model Refinix is set to use is not on this `
      + `computer. Download it yourself with the command below, then re-check.`;
    list.push({ command: `ollama pull ${s.model_configured}` });
    list.push({ label: 'Re-check now', run: () => loadStatus().catch(() => {}) });
  } else {
    chip(target, 'ready', 'enforced');
    $('c-engine-lead').textContent = 'The engine answered and the model is installed.';
    list.push({ label: 'Re-check now', run: () => loadStatus().catch(() => {}) });
  }
  facts($('c-engine-facts'), [
    ['Engine', r.reachable ? `Ollama ${r.server_version || ''}`.trim() : null,
     r.error || 'no answer from this computer'],
    ['Model in use', s.model_configured],
    ['Model installed', s.model_installed ? 'yes' : null, 'not on this computer'],
    ['Loaded in memory now', r.loaded && r.loaded.model, 'nothing loaded'],
    ['Other models here', r.models.length ? r.models.join(', ') : null,
     'the engine listed none'],
  ]);
  actions($('c-engine-actions'), list);
}

/* ---- Settings -> Models ------------------------------------------------ *
 *
 * The persistent catalogue lifecycle, not a first-run wizard. Four states are
 * kept apart because they need four different answers:
 *
 *   installed    the engine lists it here now
 *   absent       Refinix records a manifest for it and it is not installed
 *   unlisted     installed, with no recorded source or licence
 *   unavailable  the engine did not answer, so nothing is known
 *
 * Every value comes from /v1/status. Nothing is downloaded, installed or
 * removed from this page: a missing model shows the exact command the person
 * can run, which is the same rule startup already follows.
 */

const MODEL_STATE_CHIP = {
  installed: ['installed', 'enforced'],
  absent: ['not installed', 'caution'],
  unlisted: ['installed, unverified', 'observed'],
  unavailable: ['unknown', 'unknown'],
};

const SELFTEST_CHIP = {
  passed: ['self-test passed', 'enforced'],
  failed: ['self-test failed', 'fault'],
  superseded: ['self-test superseded', 'caution'],
  /* Ran and passed, against bytes nobody can see now — the engine is down or
   * the model is gone. Distinct from 'passed', which would let an uninstalled
   * model read as ready, and from 'not self-tested', which would lose the
   * fact that a check was once run. */
  unconfirmed: ['self-test not confirmed here', 'unknown'],
  unavailable: ['self-test could not run', 'unknown'],
  not_run: ['not self-tested', 'unknown'],
};

/* The worst news across this model's workflows, in that order: a failure is
 * never hidden behind another workflow's pass, and a pass only shows as one
 * when it was observed against the bytes installed now. */
function selftestSummary(model) {
  const runs = Object.values(model.selftests || {})
    .filter((run) => run.state !== 'not_run');
  // The chip names which workflow the news is about, and says when a result
  // describes bytes or check settings that are no longer what is installed.
  const named = (chipValue, list) => {
    const words = list.map((r) => (SCOPE_WORDS[r.scope] || r.scope || '')
      + (r.matches_now === false && r.state === 'failed' ? ' (older result)' : ''))
      .filter(Boolean);
    return words.length ? [`${chipValue[0]} — ${words.join(', ')}`, chipValue[1]] : chipValue;
  };
  if (!runs.length) return SELFTEST_CHIP.not_run;
  const failed = runs.filter((r) => r.state === 'failed');
  if (failed.length) return named(SELFTEST_CHIP.failed, failed);
  if (runs.some((r) => r.superseded)) return SELFTEST_CHIP.superseded;
  const passed = runs.filter((r) => r.current);
  if (passed.length) return named(SELFTEST_CHIP.passed, passed);
  if (runs.some((r) => r.state === 'passed')) return SELFTEST_CHIP.unconfirmed;
  if (runs.some((r) => r.state === 'unavailable')) return SELFTEST_CHIP.unavailable;
  return SELFTEST_CHIP.not_run;
}

/* Why a check failed, in plain words: formatting and wrong answers apart. */
const FAILURE_WORDS = {
  empty: 'formatting: the reply was empty',
  multi_line: 'formatting: answered on more than one line',
  missing_label: 'formatting: left out the requested label (older check)',
  incomplete: 'did not finish its answer within the check limit',
  extra_text: 'formatting: not in the exact form asked for',
  wrong_verdict: 'wrong answer: the verdict was backwards',
  wrong_number: 'wrong answer: the wrong number',
  invalid_output: 'the output could not be used',
  no_vision: 'it does not accept images here',
};

/* One line per workflow's check, with its reason and whether it still
 * describes this model and these settings. */
function selftestLine(run) {
  const line = document.createElement('p');
  line.className = 'selftest-line';
  const word = SCOPE_WORDS[run.scope] || run.scope;
  const state = { passed: 'passed', failed: 'failed', not_run: 'not run yet',
                  unavailable: 'could not run' }[run.state] || run.state;
  const parts = [`${word} check: ${state}`];
  if (run.state === 'failed') {
    parts.push(FAILURE_WORDS[run.failure_kind] || 'reason not recorded (older check)');
  }
  if (run.state !== 'not_run') {
    parts.push(run.matches_now ? 'matches this model and settings now'
      : run.superseded ? 'older result: the model changed'
      : run.matches_now === false ? 'older result: the model or check settings changed'
      : 'not confirmed against what is installed now');
  }
  line.textContent = parts.join(' · ') + '.';
  if (run.state === 'failed' && run.detail) {
    const why = document.createElement('span');
    why.className = 'selftest-detail';
    why.textContent = ` ${run.detail}`;
    line.append(why);
  }
  if (run.reply_excerpt) {
    const reply = document.createElement('q');
    reply.className = 'selftest-excerpt';
    // textContent only: a model's reply is shown as inert text, never markup.
    reply.textContent = run.reply_excerpt;
    const label = document.createElement('span');
    label.textContent = ' Reply: ';
    line.append(label, reply);
  }
  return line;
}

/* A problem that must stay visible while Details is closed. */
function modelAlert(model) {
  const local = model.integrity?.local || {};
  let text = null;
  let formattingOnly = false;
  if (local.state === 'mismatch') {
    text = 'Its files changed since they were installed, so it is not used.';
  } else if (model.state === 'cloud') {
    text = 'Runs on another host through Ollama, so Refinix never sends work to it.';
  } else if (model.state === 'locality_unknown') {
    text = 'Whether it runs on this computer could not be confirmed, so nothing is sent to it.';
  } else {
    const failed = Object.values(model.selftests || {})
      .filter((r) => r.state === 'failed' && r.matches_now);
    if (failed.length) {
      text = failed.map((r) => `${SCOPE_WORDS[r.scope] || r.scope} check failed — `
        + (FAILURE_WORDS[r.failure_kind] || 'see Details')).join('; ') + '.';
      // A reply in the wrong shape is worth knowing, not a fault in the model.
      formattingOnly = failed.every((r) => FORMATTING_KINDS.has(r.failure_kind));
    }
  }
  if (!text) return null;
  const alert = document.createElement('span');
  alert.className = formattingOnly ? 'model-alert model-note' : 'model-alert';
  alert.textContent = text;
  return alert;
}

const FORMATTING_KINDS = new Set(['empty', 'multi_line', 'missing_label', 'extra_text']);

function modelFactRows(model, choices = {}) {
  const p = model.provenance || {};
  const local = model.integrity?.local;
  const worker = model.integrity?.worker;
  // Refinix's own engine also reports installed files that changed (no
  // digest is published for them) and files not yet re-read this session.
  const words = {
    pending: 'installed sizes match; checked again before it loads',
    mismatch: 'changed since it was installed, so it is not used',
  };
  const integrity = [
    local?.observed || local?.state === 'mismatch'
      ? `this computer: ${words[local.state] || local.state}` : null,
    worker?.observed ? `paired worker: ${worker.state}` : null,
  ].filter(Boolean).join('; ');
  return [
    ['Where', model.locations?.length ? model.locations.join(' and ') : null,
     'not installed anywhere Refinix can see'],
    ...(model.runtime_label ? [['Runs in', model.runtime_label
      + (model.managed_by === 'Ollama' ? ' (managed by your Ollama)' : ''), null]] : []),
    ['Source', p.source, 'not recorded by Refinix'],
    ['Licence', p.licence, 'not recorded by Refinix'],
    ['Format', p.format, 'not recorded'],
    ['Integrity', integrity, 'not observed'],
    ['Expected manifest', p.manifest_sha256, 'not recorded by Refinix'],
    ['Observed here', model.digests?.local, 'not observed on this computer'],
    ['Used for', usedForWords(model, choices), 'not chosen for any workflow right now'],
    ['Evidence', p.evidence || p.note, 'nothing recorded'],
    ...(model.evidence && Object.keys(model.evidence).length
      ? [['Here', evidenceLine(model), null]] : []),
    ...(model.fit_label ? [['Fit', model.fit_label, null]] : []),
  ];
}

/* One line per workflow: compatible, checked here, measured, or not usable.
 * Never stronger than what was observed. */
const EVIDENCE_WORDS = {
  compatible: 'compatible, not yet run here', checked_here: 'checked here',
  measured: 'measured in Refinix', not_usable: 'not usable',
};
const SCOPE_WORDS = { chat: 'Chat', code: 'Code', 'documents.generate': 'Documents',
                      'documents.ocr': 'Page reading (Beta)' };
// Pinned workflows, then the ones Auto would give this model right now.
function usedForWords(model, choices) {
  const pinned = (model.selected_for || []).map((scope) => `${SCOPE_WORDS[scope] || scope} (pinned)`);
  const auto = Object.entries(choices || {})
    .filter(([scope, c]) => c && !c.pinned && !c.refusal && c.key === modelKey(model)
      && !(model.selected_for || []).includes(scope))
    .map(([scope]) => `${SCOPE_WORDS[scope] || scope} (Auto, right now)`);
  const all = [...pinned, ...auto];
  return all.length ? all.join(', ') : null;
}

function evidenceLine(model) {
  return Object.entries(model.evidence || {})
    .map(([scope, label]) => `${SCOPE_WORDS[scope] || scope}: ${EVIDENCE_WORDS[label] || label}`)
    .join(' · ');
}

async function setModelEnabled(model, enabled, button) {
  button.disabled = true;
  try {
    await api('/v1/model/enabled', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ model, enabled }),
    });
    await loadStatus();
  } catch (err) {
    notice('That model could not be changed.', 'error', err.message);
    button.disabled = false;
  }
}

/* Shown before a removal, not discovered after one.
 *
 * Refinix never removes a model itself — the engine owns its store — so what
 * it owes the person is the consequence in advance: which workflows lose their
 * model, what is kept regardless, and the exact command. */
async function showRemovalImpact(model, button) {
  button.disabled = true;
  try {
    const { impact } = await api(
      `/v1/model/impact?model=${encodeURIComponent(model)}`);
    const affected = impact.blocked_capabilities?.length
      ? `Affects: ${impact.blocked_capabilities.join(', ')}. ` : '';
    const how = impact.command
      ? ` Refinix does not remove models itself; run ${impact.command} `
        + 'yourself if you want it gone.'
      : ' Refinix does not remove models itself.';
    notice(`Removing ${model}`, 'ok', `${affected}${impact.detail}${how}`);
  } catch (err) {
    notice('That could not be checked.', 'error', err.message);
  } finally {
    button.disabled = false;
  }
}

/* "Check Chat" rather than an API scope name. */
function checkButton(scope, model) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'btn';
  button.textContent = `Check ${SCOPE_WORDS[scope] || scope}`;
  button.onclick = () => runSelfTest(scope, button, model.key || null);
  return button;
}

async function runSelfTest(scope, button, model = null) {
  button.disabled = true;
  const original = button.textContent;
  button.textContent = 'Checking…';
  try {
    // A row's check runs on that row's own model, whatever Auto would pick.
    const { selftest } = await api('/v1/model/selftest', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(model ? { scope, model } : { scope }),
    });
    notice(selftest.state === 'passed' ? 'Self-test passed.'
      : selftest.state === 'failed' ? 'Self-test failed.'
      : 'The self-test could not run.',
      selftest.state === 'passed' ? 'ok' : 'error', selftest.detail);
    await loadStatus();
  } catch (err) {
    notice('The self-test could not run.', 'error', err.message);
  } finally {
    button.disabled = false;
    button.textContent = original;
  }
}

/* Preserve a focused action only while the same row and action still exist. */
function focusedRowAction(host) {
  const active = document.activeElement;
  if (!active || !host.contains(active)) return null;
  const row = active.closest('[data-refresh-key]');
  const option = active.closest('[data-option-key]');
  return row ? { key: row.dataset.refreshKey, option: option?.dataset.optionKey,
    tag: active.tagName, text: active.textContent } : null;
}

function restoreRowAction(host, focus) {
  if (!focus) return;
  const row = Array.from(host.children).find((r) => r.dataset.refreshKey === focus.key);
  const action = row && Array.from(row.querySelectorAll('button, summary')).find(
    (a) => a.tagName === focus.tag && a.textContent === focus.text && !a.disabled
      && a.closest('[data-option-key]')?.dataset.optionKey === focus.option);
  action?.focus({ preventScroll: true });
}

function renderModelsCard(s) {
  const host = $('c-model-list');
  if (!host) return;
  const list = s.models || [];
  const local = list.filter((m) => m.locations?.includes('this computer')).length;
  const workers = list.filter((m) => m.locations?.includes('paired worker')).length;
  // "Supported and not installed" means Refinix records a manifest for it.
  // A model that is merely configured and absent is not something Refinix
  // vouches for, so it is not counted as one it supports.
  const supported = list.filter(
    (m) => m.state === 'absent' && m.provenance?.known).length;
  chip($('c-models-chip'),
       s.runtime.reachable ? `${local} here` : 'local engine not answering',
       s.runtime.reachable && local ? 'enforced' : 'unknown');
  $('c-models-lead').textContent = s.runtime.reachable
    ? `${local} model(s) are installed on this computer`
      + (workers ? `; ${workers} are visible on a paired worker` : '')
      + (supported ? `, and ${supported} Refinix supports are not.` : '.')
    : 'The AI engine did not answer, so what is installed on this computer is '
      + 'unknown.' + (workers ? ` ${workers} model(s) are visible on a paired worker.` : '')
      + ' Refinix does not guess, and it does not download anything.';

  const focus = focusedRowAction(host);
  const expanded = new Set(Array.from(host.children)
    .filter((row) => (row.querySelector?.('.model-details') || row.children[1])?.open)
    .map((row) => row.dataset.refreshKey));
  host.replaceChildren();
  for (const model of list) {
    const li = document.createElement('li');
    li.dataset.state = model.state;
    li.dataset.refreshKey = modelKey(model);

    const head = document.createElement('div');
    head.className = 'model-head';
    const name = document.createElement('span');
    const id = document.createElement('span');
    id.className = 'model-id';
    id.textContent = modelLabel(model);
    id.title = model.id;
    const where = document.createElement('span');
    where.className = 'model-where';
    // Where it is, not what state it is in: the chip beside it already says
    // that, and printing the same word twice reads as a rendering fault.
    where.textContent = (model.locations?.length
      ? model.locations.join(' and ')
      : 'not installed on this computer')
      + (model.runtime_label && model.installed ? ` · ${model.runtime_label}` : '')
      + (model.state === 'cloud' ? ' — runs on another host, not used' : '')
      + (model.enabled ? '' : ' — switched off for new work');
    name.append(id, where);
    const roles = document.createElement('span');
    roles.className = 'model-roles';
    roles.textContent = [model.installed ? modelRoleWords(model) : null, model.fit_label]
      .filter(Boolean).join(' · ');
    name.append(roles);
    const alert = modelAlert(model);
    if (alert) name.append(alert);
    const badge = document.createElement('span');
    const [chipText, chipKind] = MODEL_STATE_CHIP[model.state]
      || MODEL_STATE_CHIP.unavailable;
    badge.className = 'chip chip-' + (model.enabled ? chipKind : 'unknown');
    badge.textContent = model.enabled ? chipText : 'switched off';
    head.append(name, badge);

    // Provenance, hashes, runtime and every check: one press away, never
    // removed. A native <details> is keyboard operable and reports its open
    // state to assistive technology by itself.
    const details = document.createElement('details');
    details.className = 'model-details';
    details.open = expanded.has(li.dataset.refreshKey);
    const summary = document.createElement('summary');
    summary.textContent = 'Details';
    const dl = document.createElement('dl');
    dl.className = 'model-facts';
    for (const [key, value, fallback] of modelFactRows(model, s.model_choices)) {
      const row = document.createElement('div');
      const dt = document.createElement('dt');
      dt.textContent = key;
      row.append(dt, cell(value, fallback));
      dl.append(row);
    }
    const checks = document.createElement('div');
    checks.className = 'selftest-rows';
    details.append(summary, dl, checks);

    const row = document.createElement('div');
    row.className = 'model-actions';
    const [testText, testKind] = selftestSummary(model);
    const test = document.createElement('span');
    test.className = 'chip chip-' + testKind;
    test.textContent = testText;
    row.append(test);

    if (model.setup?.kind === 'command') {
      // Refinix gives no terminal steps. An Ollama model is installed with
      // Ollama itself; Refinix uses it once it is there.
      const note = document.createElement('p');
      note.className = 'fit-note';
      note.textContent = 'Available through Ollama: once Ollama has it, Refinix '
        + 'uses it without copying it.';
      row.append(note);
    }
    // Refinix's own engine: download or import only when the person asks,
    // and show a download or import that is running or just ended.
    const operation = model.origin === 'ollama' ? null : (s.provisioning || {})[model.id];
    if (operation) row.append(provisioningLine(model.id, operation));
    if (model.setup?.pending_plan && !operation) {
      const pending = document.createElement('p');
      pending.className = 'provisioning-line';
      pending.textContent = model.setup.already_staged_bytes
        ? `${gib(model.setup.already_staged_bytes)} GB staged; ready to resume.`
        : 'Download plan saved; waiting for your confirmation.';
      row.append(pending);
    }
    if (model.setup?.kind === 'download' && !['running', 'queued'].includes(operation?.state)) {
      const download = document.createElement('button');
      download.type = 'button';
      download.className = 'btn';
      download.textContent = (operation && ['failed', 'cancelled'].includes(operation.state))
        || model.setup.already_staged_bytes ? 'Resume download…' : `Download (${gib(model.setup.download_bytes)} GB)`;
      download.onclick = () => downloadModel(model.id, download);
      row.append(download);
      if (nativeBridge()?.choose_model_files) {
        const importer = document.createElement('button');
        importer.type = 'button';
        importer.className = 'btn';
        importer.textContent = 'Import files…';
        importer.onclick = () => importModel(model.id, importer);
        row.append(importer);
      }
    }
    // Checks run on this row's model. With Auto as the default, "the model
    // selected for a workflow" is no longer the only one worth checking.
    const checkable = model.installed && model.locality !== 'remote'
      && (model.eligible_scopes?.length || model.selected_for?.length);
    const scopes = checkable
      ? (model.eligible_scopes?.length ? model.eligible_scopes : model.selected_for) : [];
    for (const run of Object.values(model.selftests || {})) {
      if (run.state !== 'not_run' || scopes.includes(run.scope)) {
        const line = selftestLine(run);
        if (scopes.includes(run.scope) && (s.selftest_scopes || []).includes(run.scope)) {
          line.append(checkButton(run.scope, model));
        }
        checks.append(line);
      }
    }
    for (const scope of scopes) {
      if (!(s.selftest_scopes || []).includes(scope) || model.selftests?.[scope]) continue;
      const line = selftestLine({ scope, state: 'not_run' });
      line.append(checkButton(scope, model));
      checks.append(line);
    }
    if (model.installed && model.state !== 'cloud') {
      const toggle = document.createElement('button');
      toggle.type = 'button';
      toggle.className = 'btn';
      toggle.textContent = model.enabled ? 'Switch off for new work'
                                         : 'Switch back on';
      toggle.onclick = () => setModelEnabled(modelKey(model), !model.enabled, toggle);
      const impact = document.createElement('button');
      impact.type = 'button';
      impact.className = 'btn';
      const removable = model.removable !== undefined ? model.removable
        : (s.engine?.mode === 'managed') && !!model.provenance?.known;
      impact.textContent = removable ? 'Remove…' : 'What removing this affects';
      impact.onclick = () => (removable ? removeModel(modelKey(model), impact)
                                        : showRemovalImpact(modelKey(model), impact));
      row.append(toggle, impact);
    }

    li.append(head, details, row);
    host.append(li);
  }

  const note = $('c-models-note');
  if (note) {
    note.textContent =
      'Refinix never downloads or removes a model on its own: only when you '
      + 'choose to, after seeing its source, size and checksums. Switching a '
      + 'model off stops it being chosen for new work; it does not delete it, '
      + 'and nothing you have written or generated is removed with it — not '
      + 'even when the model itself is removed. A self-test shows a capability '
      + 'ran once here — it is not a measure of answer quality.';
  }
  restoreRowAction(host, focus);
}

const gib = (bytes) => (Number(bytes || 0) / 1024 ** 3).toFixed(1);

/* Settings -> Updates. Nothing here checks on its own: the person presses
 * Check for updates, and only a signed, verified offer is shown. There is no
 * Install control in this build, so none is drawn; a verified package's
 * folder is shown instead. */
/* How requests pick a model, in one sentence per workflow. */
function renderModelChoiceNote(s) {
  const host = $('c-auto-note');
  if (!host) return;
  const choices = s.model_choices || {};
  const parts = Object.entries(SCOPE_WORDS).map(([scope, word]) => {
    const choice = choices[scope] || {};
    const pinned = s.model_selections?.[scope] && s.model_selections[scope] !== 'auto';
    const row = (s.models || []).find((m) => modelKey(m) === choice.key);
    const name = row ? modelLabel(row) : null;
    if (choice.refusal) return `${word}: ${pinned ? 'your pinned model cannot run it' : 'no installed model fits yet'}`;
    return `${word}: ${pinned ? 'pinned to' : 'Auto, now'} ${name || 'a model'}`;
  });
  host.textContent = (s.auto_model?.detail ? s.auto_model.detail + ' ' : '')
    + parts.join(' · ') + '.';
}

/* The person's Ollama: version, whether it meets the baseline, Start, update. */
function renderOllamaLine(s) {
  const host = $('c-ollama');
  if (!host) return;
  host.replaceChildren();
  const o = s.ollama;
  if (!o || !o.active) return;
  const text = document.createElement('span');
  if (o.reachable) {
    text.textContent = `Ollama ${o.version || ''} is answering`
      + (o.update_recommended
        ? ` — older than ${o.baseline?.minimum}, so its models are not used until it is updated.`
        : '. Its models run through Ollama, without copying them.')
      + (o.cloud_models?.length
        ? ` Cloud models (${o.cloud_models.join(', ')}) run on another host and are not used.`
        : '');
  } else if (o.installed) {
    text.textContent = 'Ollama is installed but not running. Start it to use the '
      + 'models you already have there.';
  } else if (o.installed === null) {
    text.textContent = 'Ollama is not answering on this computer.';
  } else {
    text.textContent = 'Ollama is not installed. That is fine: Refinix can download '
      + 'and run models itself.';
  }
  host.append(text);
  if (o.startable) {
    const start = document.createElement('button');
    start.type = 'button';
    start.className = 'btn';
    start.textContent = 'Start Ollama';
    start.onclick = () => { start.disabled = true; startOllama(); };
    host.append(start);
  }
  if (o.update_recommended) {
    const update = document.createElement('button');
    update.type = 'button';
    update.className = 'btn';
    update.textContent = 'Get the current Ollama';
    update.onclick = () => openLink(o.update_url);
    host.append(update);
  }
}

/* ---- Settings -> Overview and setup ----------------------------------- *
 *
 * Opens Settings with three answers — is local AI ready, which models can I
 * use, what next — and the one action that matters now. Everything below it
 * (the hardware Refinix observed at startup, the person's Ollama models,
 * choices by kind of work) comes from /v1/status; nothing is counted, started
 * or downloaded here without the person pressing a button.
 */

const STRENGTH_WORDS = { general: 'general use', code: 'coding', vision: 'images',
                         reasoning: 'reasoning', ocr: 'page reading' };
const EVIDENCE_SOURCE_WORDS = { 3: "publisher's card", 2: "repository's tags",
                                1: "model file's metadata" };

/* What a model is documented to be good at, or limited to, in plain words. */
function modelRoleWords(model) {
  const source = EVIDENCE_SOURCE_WORDS[model.evidence_level];
  const excluded = Object.keys(model.auto_excluded || {});
  if (excluded.length) {
    return `Auto does not use it for ${excluded.map((sc) => SCOPE_WORDS[sc] || sc).join(', ')}: `
      + 'its check there did not finish within the check limit (current model and settings)';
  }
  if (model.limited_to?.length) {
    return `Documented for ${model.limited_to.map((r) => STRENGTH_WORDS[r] || r).join(', ')} only`
      + (source ? ` (${source})` : '');
  }
  if (model.hints?.length) {
    return `Good for: ${model.hints.map((r) => STRENGTH_WORDS[r] || r).join(', ')}`
      + (source ? ` (${source})` : '');
  }
  return 'Strengths not documented — usable; Auto prefers documented models';
}

const NEEDS_SETUP = (s) => !!(s.readiness && s.readiness.state !== 'ok');

/* The footer link to Setup is always there, so setup can be reopened at any
 * time; only the attention badge and outline depend on readiness. */
function renderSetupAction(s) {
  const action = $('setup-action');
  const needs = NEEDS_SETUP(s);
  if (action) {
    action.hidden = false;
    action.dataset.attention = needs ? 'true' : 'false';
  }
  const link = $('settings-link');
  if (link) link.dataset.attention = needs ? 'true' : 'false';
  const badge = $('settings-attention');
  if (badge) badge.hidden = !needs;
}

/* On the first launch of this data, Setup opens by itself — once. The
 * coordinator remembers it, because the desktop window keeps no storage. */
function openSetupOnce(s) {
  if (!s.setup || s.setup.first_opened) return false;
  postJson('/v1/setup', { first_opened: true }).catch(() => {});
  const here = typeof location !== 'undefined' ? location : null;
  if (!here) return true;
  if ($('setup')) {
    $('setup').scrollIntoView?.({ block: 'start' });
  } else {
    here.href = '/control.html#setup';
  }
  return true;
}

async function saveSetup(change, success) {
  try {
    await postJson('/v1/setup', change);
    if (success) notice(success[0], 'ok', success[1]);
    await loadStatus();
  } catch (err) {
    notice('That choice could not be saved.', 'error', err.message);
  }
}

function hardwareWords(s) {
  const f = (s.hardware && s.hardware.facts) || {};
  const memory = (s.hardware && s.hardware.memory) || {};
  const parts = [];
  if (f.cpu_brand) parts.push(f.cpu_brand);
  if (f.memory_total_bytes) parts.push(`${gib(f.memory_total_bytes)} GB memory`);
  if (memory.capacity_bytes) {
    parts.push(`about ${gib(memory.capacity_bytes)} GB usable for models (estimated)`);
  }
  if (f.disk_free_bytes) parts.push(`${gib(f.disk_free_bytes)} GB free disk`);
  return parts.length
    ? `${parts.join(' · ')}. Read when Refinix started; suggestions below use it.`
    : 'Refinix could not read this computer\'s memory and disk yet, so model fit is unknown.';
}

function usableModels(s) {
  return (s.models || []).filter((m) => m.installed && m.locality === 'local');
}

function autoWords(s) {
  const choices = s.model_choices || {};
  return Object.entries(SCOPE_WORDS).map(([scope, word]) => {
    const choice = choices[scope] || {};
    if (choice.refusal) return `${word}: none suitable yet`;
    const row = (s.models || []).find((m) => modelKey(m) === choice.key);
    return `${word}: ${row ? modelLabel(row) : 'a model'}${choice.pinned ? ' (your choice)' : ''}`;
  }).join(' · ');
}

function renderOverview(s) {
  if (!$('o-ready')) return;
  const ready = s.readiness || {};
  chip($('o-chip'), ready.state === 'ok' ? 'ready'
    : ready.state === 'failed' ? 'needs repair' : 'needs setup',
  ready.state === 'ok' ? 'enforced' : ready.state === 'failed' ? 'fault' : 'caution');

  const setup = s.setup || {};
  const intro = $('o-intro');
  intro.hidden = !!setup.intro_dismissed;
  const introActions = [];
  introActions.push(setup.intro_dismissed
    ? { label: 'Show the setup explanation',
        run: () => saveSetup({ intro_dismissed: false }) }
    : { label: 'Hide this explanation',
        run: () => saveSetup({ intro_dismissed: true }) });
  actions($('o-intro-actions'), introActions);

  $('o-ready').textContent = ready.state === 'ok'
    ? 'Yes. Chat can run on this computer.'
    : `Not yet. ${ready.message || ''}`.trim();
  const here = usableModels(s);
  const usable = here.filter((m) => m.enabled && m.eligible_scopes?.length);
  $('o-models').textContent = here.length
    ? `${usable.length} of ${here.length} installed model(s) can take work now. `
      + `Auto right now — ${autoWords(s)}.`
    : 'None installed yet. Use your Ollama models, or download one below.';
  $('o-next').textContent = ready.state === 'ok'
    ? 'Nothing is required. Ask something in Chat, or add models for other kinds of work below.'
    : (ready.detail || ready.message || 'Check again.');
  actions($('o-actions'), readinessActions(s));
  $('o-hardware').textContent = hardwareWords(s);
  renderOllamaPanel(s);
  renderCategories(s);
}

/* The person's Ollama models: found, explained, and usable without a copy. */
function renderOllamaPanel(s) {
  const host = $('o-ollama');
  if (!host) return;
  host.replaceChildren();
  const o = s.ollama || {};
  const say = (text) => {
    const p = document.createElement('p');
    p.className = 'card-note';
    p.textContent = text;
    host.append(p);
  };
  if (!o.active) {
    say('This copy of Refinix does not use Ollama.');
    return;
  }
  if (!o.reachable) {
    if (o.installed) {
      say('Start Ollama to check your models. Refinix starts it only when you press '
          + 'the button, and stops it when you quit only if Refinix started it.');
      if (o.startable) {
        const row = document.createElement('div');
        row.className = 'card-actions';
        host.append(row);
        actions(row, [{ label: 'Start Ollama', run: startOllama }]);
      }
    } else if (o.installed === null) {
      say('Ollama is not answering on this computer.');
    } else {
      say('Ollama is not installed. That is fine: choose models to download below.');
    }
    return;
  }
  const found = (s.models || []).filter((m) => m.origin === 'ollama' && m.installed);
  const local = found.filter((m) => m.locality === 'local');
  say(`Found ${local.length} model${local.length === 1 ? '' : 's'} in Ollama on this computer`
      + (o.version ? ` (Ollama ${o.version})` : '') + '. Refinix uses these files '
      + 'through Ollama; using them does not download another copy.'
      + (o.update_recommended ? ` This Ollama is older than ${o.baseline?.minimum}; `
         + 'update it to use these models.' : ''));
  const list = document.createElement('ul');
  list.className = 'found-list';
  for (const model of local) {
    const li = document.createElement('li');
    const name = document.createElement('strong');
    name.textContent = modelLabel(model);
    const roles = document.createElement('span');
    const can = (model.eligible_scopes || []).map((sc) => SCOPE_WORDS[sc] || sc);
    roles.textContent = ` — ${modelRoleWords(model)}`
      + (can.length ? `. Can run: ${can.join(', ')}.` : '. Cannot run a Refinix workflow here.')
      + (model.enabled ? '' : ' Switched off for new work.');
    li.append(name, roles);
    list.append(li);
  }
  if (local.length) host.append(list);
  if (o.cloud_models?.length) {
    say(`Cloud models (${o.cloud_models.join(', ')}) run on another host and are not used.`);
  }
  const chosen = (s.setup || {}).choice === 'existing_models';
  const buttons = document.createElement('div');
  buttons.className = 'card-actions';
  host.append(buttons);
  actions(buttons, [
    ...(local.length && !chosen ? [{
      label: 'Use existing models',
      run: () => saveSetup({ choice: 'existing_models', intro_dismissed: true },
        ['Using your Ollama models.', 'Auto now chooses among them for each request. '
         + 'Nothing was copied or downloaded, and no model was switched on or off.']),
    }] : []),
    { label: 'Review models', run: () => $('models')?.scrollIntoView?.({ block: 'start' }) },
  ]);
  if (chosen && local.length) say('You chose to use these models. Auto picks among them per request.');
}

/* Choices by kind of work. Any combination; downloads run one after another. */
function categoryOption(option, s) {
  const li = document.createElement('li');
  li.dataset.optionKey = option.key || option.id;
  li.dataset.state = option.installed ? 'installed' : 'absent';
  const name = document.createElement('span');
  name.className = 'model-id';
  name.textContent = option.display_name;
  const sub = document.createElement('span');
  sub.className = 'model-where';
  sub.textContent = [option.runtime_label,
    option.storage_bytes ? `${gib(option.storage_bytes)} GB` : null,
    option.fit_label, option.licence].filter(Boolean).join(' · ');
  li.append(name, sub);
  const operation = (s.provisioning || {})[option.id];
  if (option.installed) {
    const here = document.createElement('span');
    here.className = 'fit-note';
    here.textContent = option.origin === 'ollama' ? 'Already here, in Ollama — no download'
      : 'Already here';
    li.append(here);
  } else if (operation && ['running', 'queued'].includes(operation.state)) {
    li.append(provisioningLine(option.id, operation));
  } else if (option.disk_short) {
    const short = document.createElement('span');
    short.className = 'fit-note';
    short.textContent = 'Not enough free disk space for this download now.';
    li.append(short);
  } else if (option.download) {
    const download = document.createElement('button');
    download.type = 'button';
    download.className = 'btn';
    download.textContent = `Download (${gib(option.storage_bytes)} GB)`;
    download.onclick = () => downloadModel(option.id, download);
    li.append(download);
  }
  return li;
}

function renderCategories(s) {
  const host = $('o-categories');
  if (!host) return;
  const focus = focusedRowAction(host);
  const expanded = new Set(Array.from(host.children)
    .filter((box) => box.dataset.expanded === 'true').map((box) => box.dataset.refreshKey));
  host.replaceChildren();
  const categories = (s.categories || []).filter(
    (c) => c.initial.length || c.more.length || c.id !== 'other');
  const note = $('o-categories-note');
  if (note) {
    note.textContent = categories.some((c) => c.initial.some((o) => o.download))
      ? 'Estimates from this computer\'s memory and each model\'s published size — '
        + 'not measurements. Choose any combination: one model, one per kind of work, '
        + 'several in one, or none. One model can serve several kinds of work, so it '
        + 'is never downloaded twice. Downloads run one after another and can be cancelled.'
      : 'Downloads run in the Refinix engine, which this copy does not include.';
  }
  for (const category of categories) {
    const box = document.createElement('section');
    box.className = 'category';
    box.dataset.refreshKey = category.id;
    const head = document.createElement('h4');
    head.textContent = category.label;
    const detail = document.createElement('p');
    detail.className = 'card-note';
    detail.textContent = category.detail;
    box.append(head, detail);
    const list = document.createElement('ul');
    list.className = 'model-list';
    list.append(...category.initial.map((o) => categoryOption(o, s)));
    if (!category.initial.length) {
      const none = document.createElement('li');
      none.textContent = 'Nothing documented for this yet. Browse Hugging Face under Models.';
      list.append(none);
    }
    box.append(list);
    if (category.more.length) {
      const more = document.createElement('ul');
      more.className = 'model-list';
      more.hidden = !expanded.has(category.id);
      box.dataset.expanded = String(!more.hidden);
      more.append(...category.more.map((o) => categoryOption(o, s)));
      const toggle = document.createElement('button');
      toggle.type = 'button';
      toggle.className = 'btn';
      toggle.textContent = more.hidden ? `Show more (${category.more.length})` : 'Show fewer';
      toggle.setAttribute('aria-expanded', String(!more.hidden));
      toggle.onclick = () => {
        more.hidden = !more.hidden;
        box.dataset.expanded = String(!more.hidden);
        toggle.setAttribute('aria-expanded', String(!more.hidden));
        toggle.textContent = more.hidden ? `Show more (${category.more.length})` : 'Show fewer';
      };
      box.append(toggle, more);
    }
    host.append(box);
  }
  restoreRowAction(host, focus);
}

/* Browse Hugging Face: search, pick a file, see the pinned plan, then download. */
async function hubSearch(event) {
  event?.preventDefault?.();
  const query = ($('c-hub-query').value || '').trim();
  const host = $('c-hub-results');
  if (!query) return;
  host.replaceChildren();
  try {
    const { results } = await postJson('/v1/hub/search', { query });
    if (!results.length) {
      const li = document.createElement('li');
      li.textContent = 'No GGUF repositories matched.';
      host.append(li);
    }
    for (const item of results) host.append(hubRepositoryRow(item));
  } catch (err) {
    notice('Hugging Face could not be searched.', 'error', err.message);
  }
}

function hubRepositoryRow(item) {
  const li = document.createElement('li');
  const head = document.createElement('div');
  head.className = 'model-head';
  const name = document.createElement('span');
  const id = document.createElement('span');
  id.className = 'model-id';
  id.textContent = item.repo;
  const sub = document.createElement('span');
  sub.className = 'model-where';
  sub.textContent = item.gated ? 'needs a Hugging Face account — not supported'
    : `${item.downloads ?? 0} downloads`;
  name.append(id, sub);
  head.append(name);
  const row = document.createElement('div');
  row.className = 'model-actions';
  if (!item.gated && !item.private) {
    const open = document.createElement('button');
    open.type = 'button';
    open.className = 'btn';
    open.textContent = 'See files';
    open.onclick = () => hubFiles(item.repo, row, open);
    row.append(open);
  }
  li.append(head, row);
  return li;
}

async function hubFiles(repo, row, button) {
  button.disabled = true;
  try {
    const listing = await postJson('/v1/hub/repository', { repo });
    renderHubFiles(repo, listing, row);
  } catch (err) {
    notice('That repository could not be read.', 'error', err.message);
    button.disabled = false;
  }
}

// The coordinator says which projectors belong to each file's model. One named
// for exactly that model, and only one, is added on its own, with text only
// beside it; several, or one the repository does not tie to this file, are
// the person's choice, text only included. A projector is never paired by its
// position in the listing.
function hubPairingPlan(choice) {
  const projectors = choice.projectors || [];
  if (!projectors.length) return { mode: 'text', projector: null };
  if (projectors.length === 1 && choice.pairing !== 'ambiguous') {
    return { mode: 'paired', projector: projectors[0].file };
  }
  return { mode: 'choose', projector: null };
}

const HUB_PLAN_WORDS = { text: 'text only', paired: 'with its image projector',
  choose: 'choose image support' };

function hubButton(text, onclick) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'btn';
  button.textContent = text;
  button.onclick = () => onclick(button);
  return button;
}

function renderHubFiles(repo, listing, row) {
  row.replaceChildren();
  const meta = document.createElement('p');
  meta.className = 'fit-note';
  meta.textContent = [`revision ${listing.revision.slice(0, 12)}…`,
    listing.licence ? `licence tag: ${listing.licence}` : 'no licence stated',
    listing.base_model ? `base: ${listing.base_model}` : null,
    listing.architecture ? `architecture: ${listing.architecture}` : null]
    .filter(Boolean).join(' · ');
  row.append(meta);
  for (const choice of listing.choices) {
    const plan = hubPairingPlan(choice);
    const pick = hubButton(`${choice.file}${choice.parts.length > 1
      ? ` (+${choice.parts.length - 1} parts)` : ''} — ${gib(choice.size)} GB · `
      + HUB_PLAN_WORDS[plan.mode], (button) => (plan.mode === 'choose'
      ? renderHubProjectors(repo, listing, choice, row)
      : hubResolve(repo, choice.file, listing.revision, plan.projector, button)));
    if (plan.projector) pick.title = plan.projector;
    row.append(pick);
    if (plan.mode === 'paired') {
      row.append(hubButton(`${choice.file} · text only`,
        (button) => hubResolve(repo, choice.file, listing.revision, null, button)));
    }
  }
}

function renderHubProjectors(repo, listing, choice, row) {
  row.replaceChildren();
  const note = document.createElement('p');
  note.className = 'fit-note';
  note.textContent = choice.pairing === 'ambiguous'
    ? `${choice.file}: nothing in this repository ties these image projectors to `
      + 'this exact model — one may be for a related model or another model '
      + 'here. Add one only if you know it belongs to this model.'
    : `${choice.file}: more than one image projector is published for this `
      + 'model. Choose one, or text only.';
  row.append(note);
  // Chosen here, by the person: that is what `projector_confirmed` records.
  for (const projector of choice.projectors) {
    row.append(hubButton(`With ${projector.file} — ${gib(projector.size)} GB`,
      (button) => hubResolve(repo, choice.file, listing.revision, projector.file, button,
                             true)));
  }
  row.append(
    hubButton('Text only (no image input)',
      (button) => hubResolve(repo, choice.file, listing.revision, null, button)),
    hubButton('Back to files', () => renderHubFiles(repo, listing, row)));
}

async function hubResolve(repo, file, revision, projector, button, confirmed = false) {
  button.disabled = true;
  try {
    const { entry } = await postJson('/v1/hub/resolve', {
      repo, file, revision, projector, projector_confirmed: Boolean(projector && confirmed),
    });
    await downloadModel(entry.id, button);
  } catch (err) {
    notice('That model could not be prepared for download.', 'error', err.message);
  } finally {
    button.disabled = false;
  }
}

function initHubBrowse() {
  const form = $('c-hub-form');
  if (form && form.addEventListener) form.addEventListener('submit', hubSearch);
}

/* ---- Updates ------------------------------------------------------------
 * One reading of the update state drives both the header control (Chat, Code
 * and Settings) and Settings -> Updates. Nothing here checks on its own:
 * opening the panel, loading a page, polling and the browser's "online" event
 * only redraw what the coordinator already reports. A check, a download, an
 * install each start from a click.
 *
 * Online-only: the header control appears only while the computer reports a
 * network connection (navigator.onLine — a hint, never proof) and hides in
 * every state when it does not. Settings keeps everything that works without
 * the internet: Cancel, Install and restart for a verified download, Import,
 * the update folder on internal builds, and what is kept for going back. */
let updateBusy = '';
let updatePollTimer = null;
let updateNoticeShown = false;
let uiReadySent = false;
let updatePopoverOpen = false;

function setUpdateBusy(state) {
  updateBusy = state;
  renderUpdateControl(lastStatus);
  renderUpdatesCard(lastStatus || {});
}

function online() {
  return !(typeof navigator !== 'undefined' && navigator && navigator.onLine === false);
}

function mb(bytes) {
  return bytes == null ? null : `${Math.max(1, Math.round(bytes / 1048576))} MB`;
}

function verifiedForOffer(download, offer) {
  return download && download.state === 'verified'
    && (!offer || (download.version === offer.version && download.target === offer.target));
}

function updateView(u) {
  u = u || {};
  const d = u.download || null;
  const offer = u.offer || null;
  const install = u.install || {};
  const last = u.last_check || null;
  const since = last && last.last_success ? ` Last successful check: ${last.last_success}.` : '';
  if (updateBusy === 'checking') return { state: 'checking', label: 'Checking for updates…', detail: '' };
  if (updateBusy === 'importing') return { state: 'importing', label: 'Importing the update…', detail: '' };
  if (updateBusy === 'cancelling') return { state: 'cancelling', label: 'Cancelling the download…', detail: '' };
  if (updateBusy === 'cancelling-install') return { state: 'cancelling', label: 'Cancelling the prepared update…', detail: '' };
  if (updateBusy === 'installing') {
    return { state: 'installing', label: 'Installing — Refinix will close and open again',
             detail: 'Your conversations, documents and models are kept.' };
  }
  if (updateBusy === 'preparing' || install.state === 'preparing') return { state: 'preparing', label: 'Preparing the update…', detail: '' };
  if (updateBusy === 'downloading' && (!d || d.state !== 'running')) {
    return { state: 'downloading', label: 'Starting the download…', detail: '' };
  }
  if (install.state === 'ready') {
    return { state: 'ready', label: `Version ${install.version} is ready to install`,
             detail: u.install_note || '' };
  }
  if (install.state === 'failed') {
    return { state: 'failed', label: 'The update could not be prepared',
             detail: `${install.error || ''} Nothing was changed.`.trim() };
  }
  if (d && d.state === 'running') {
    const pct = d.bytes_total ? Math.floor((100 * d.bytes_done) / d.bytes_total) : 0;
    return { state: 'downloading', label: `Getting version ${d.version}… ${pct}%`, detail: '' };
  }
  if (verifiedForOffer(d, offer)) {
    const needsPrepare = u.install_supported && u.install_method === 'deb';
    return { state: 'verified', label: `Version ${d.version} is downloaded and verified`,
             detail: needsPrepare
               ? 'Next, prepare it: Ubuntu asks for an administrator password so the '
                 + 'package can be checked again in protected storage. Nothing is installed yet.'
               : u.install_supported ? (u.install_note || '') : (u.install_reason || '') };
  }
  if (d && (d.state === 'failed' || d.state === 'cancelled')) {
    return { state: 'failed', label: d.state === 'cancelled' ? 'The download was cancelled'
                                                             : 'The download did not complete',
             detail: d.error || 'The installed version is unchanged.' };
  }
  if (offer) {
    return { state: 'available', label: `Version ${offer.version} is available`,
             detail: [offer.size ? `${mb(offer.size)}.` : '', offer.notes || ''].join(' ').trim() };
  }
  if (last && last.result === 'up_to_date') {
    return { state: 'current', label: u.source === 'folder' ? 'No newer verified update'
                                                            : 'Refinix is up to date',
             detail: `${last.detail || ''} Checked ${last.at}.`.trim() };
  }
  if (last && last.result === 'incomplete') {
    return { state: 'incomplete', label: 'Not every update was checked', detail: last.detail || '' };
  }
  if (last && last.result === 'unreachable') {
    return { state: 'unreachable', label: "Couldn't reach the update server",
             detail: `${last.detail || ''}${since}`.trim() };
  }
  if (last && last.result === 'failed') {
    return { state: 'failed', label: 'The check did not complete', detail: `${last.detail || ''}${since}`.trim() };
  }
  return { state: 'idle', label: 'Not checked yet', detail: '' };
}

/* The buttons for the current state. `header` drops the ones that belong only
   in Settings, and every connected action needs the online hint. */
function updateActions(u, header) {
  u = u || {};
  const list = [];
  const d = u.download || null;
  const offer = u.offer || null;
  const install = u.install || {};
  const isOnline = online();
  const busy = Boolean(updateBusy) || install.state === 'preparing';
  if (busy) return list;
  if (d && d.state === 'running') {
    list.push({ label: 'Cancel download', run: () => updateStep('/v1/updates/cancel') });
    return list;
  }
  const verified = verifiedForOffer(d, offer);
  // Ubuntu .deb: preparing is its own step, behind an administrator password;
  // Install and restart appears only once that admission succeeded.
  const separatePrepare = u.install_method === 'deb' && install.state !== 'ready';
  if (verified && separatePrepare && u.install_supported) {
    list.push({ label: 'Prepare (asks for your password)', run: () => prepareUpdate() });
  } else if ((verified || install.state === 'ready') && u.install_supported
      && nativeBridge() && nativeBridge().install_update) {
    list.push({ label: 'Install and restart', run: () => installAndRestart() });
  }
  if (install.state === 'ready') {
    list.push({ label: 'Cancel prepared update', run: () => updateStep('/v1/updates/cancel-install') });
  } else if (!verified && offer) {
    const fromFolder = offer.source && offer.source.kind === 'bundle';
    if (fromFolder) {
      list.push({ label: `Get ${offer.version} from the update folder`,
                  run: () => updateStep('/v1/updates/download', true) });
    } else if (isOnline && u.can_check) {
      list.push({ label: `Download ${offer.version}`, run: () => updateStep('/v1/updates/download', true) });
    }
  }
  if (u.can_check && isOnline && (u.source === 'https' || (header && u.source === 'folder'))) {
    list.push({ label: 'Check for updates', run: () => checkForUpdates(u.source) });
  }
  if (!header && u.source === 'folder') {
    list.push({ label: 'Check update folder', run: () => checkForUpdates('folder') });
  }
  if (!header && install.state !== 'ready' && u.can_import && nativeBridge() && nativeBridge().choose_update_bundle) {
    list.push({ label: 'Import update…', run: () => importUpdate() });
  }
  return list;
}

function renderUpdatesCard(s) {
  if (!$('c-updates-facts')) return;
  const u = s.updates || {};
  const v = updateView(u);
  const kinds = { ready: 'enforced', verified: 'enforced', current: 'enforced',
                  available: 'caution', downloading: 'caution', preparing: 'caution',
                  checking: 'caution', installing: 'caution', incomplete: 'caution',
                  importing: 'caution', cancelling: 'caution',
                  unreachable: 'fault', failed: 'fault' };
  const chips = { ready: 'ready to install', verified: 'package verified', current: 'up to date',
                  available: 'update available', downloading: 'downloading',
                  preparing: 'preparing', checking: 'checking', installing: 'installing',
                  importing: 'importing', cancelling: 'cancelling',
                  incomplete: 'not all checked', unreachable: "couldn't reach",
                  failed: 'check failed', idle: 'not checked' };
  chip($('c-updates-chip'), chips[v.state] || 'not checked', kinds[v.state] || 'unknown');
  $('c-updates-lead').textContent = u.unavailable
    || 'Refinix checks for updates only when you ask, and offers one only after '
       + 'its signed details are verified.';
  const offer = u.offer;
  const download = u.download;
  const last = u.last_check;
  const kept = u.kept;
  facts($('c-updates-facts'), [
    ['Installed version', u.version ? `${u.version} (${u.maturity === 'preview'
      ? 'tester preview' : u.maturity === 'beta' ? 'Beta' : u.channel})` : null,
     'not reported'],
    ['Updates come from', u.source === 'folder' ? `the update folder ${u.folder}`
      : u.source === 'https' ? 'the online update channel' : null, 'no update source'],
    ['Last check', last ? `${last.at} — ${last.detail}` : null, 'not checked yet'],
    ['Offered', offer ? `${offer.version}, ${gib(offer.size)} GB` : null,
     last && last.result === 'up_to_date' ? 'nothing newer' : 'nothing offered'],
    ['What changed', (offer && offer.notes) || null, offer ? 'no notes' : '—'],
    ['Download', download ? (download.state === 'running'
      ? `${gib(download.bytes_done)} of ${gib(download.bytes_total)} GB`
      : download.state === 'verified' ? `verified — ${download.version}`
      : download.error || download.state) : null, 'not downloaded'],
    ['Install', u.install_supported ? v.label : (u.install_reason || null), 'not available'],
    ...(u.install_capability === 'provisional' ? [['How installing was checked',
      'Beta: checked on hosted test machines; not yet confirmed on your kind of computer. '
        + 'Your work and the previous version are kept for going back.', '—']] : []),
    ['Kept for going back', kept && (kept.previous_package
      ? `version ${kept.previous_version} (${kept.package_available ? 'package available' : 'package missing'})`
      : kept.previous_app && `version ${kept.previous_version} (${mb(kept.previous_app_bytes) || 'size unknown'})`),
      'nothing yet'],
    ['Data copy', kept && kept.data_copy && (mb(kept.data_copy_bytes) || 'available'), 'none available'],
  ]);
  actions($('c-updates-actions'), updateActions(u, false));
  const note = $('c-updates-note');
  if (!online() && u.can_check && u.source === 'https') {
    note.textContent = 'Connect to the internet to check for updates. Importing an update, '
      + 'installing one already downloaded, and cancelling still work offline.';
  } else if (v.detail) {
    note.textContent = v.detail;
  } else {
    note.textContent = 'Checking sends nothing about this computer, your work or your models.';
  }
}

/* The header control: shown only for a build that can update, while online. */
function renderUpdateControl(s) {
  const btn = $('update-toggle');
  if (!btn) return;
  const u = (s && s.updates) || {};
  const show = Boolean(u.header_eligible) && online();
  btn.hidden = !show;
  if (!show) {
    if (updatePopoverOpen) closeUpdatePopover(false);
    return;
  }
  const v = updateView(u);
  const dot = $('update-dot');
  if (dot) dot.hidden = !['available', 'verified', 'ready'].includes(v.state);
  const label = `Updates: ${v.label}`;
  btn.setAttribute('aria-label', label);
  btn.title = label;
  if (['checking', 'downloading', 'preparing', 'installing', 'importing', 'cancelling'].includes(v.state)) {
    btn.setAttribute('data-busy', '');
  } else {
    btn.removeAttribute('data-busy');
  }
  if (updatePopoverOpen) renderUpdatePopover(u);
}

function renderUpdatePopover(u) {
  const v = updateView(u);
  $('update-popover-state').textContent = v.label;
  $('update-popover-detail').textContent = v.detail || (u.version ? `Installed: ${u.version}` : '');
  const list = updateActions(u, true);
  list.push({ label: 'Later', run: () => closeUpdatePopover(true) });
  actions($('update-popover-actions'), list);
}

function openUpdatePopover() {
  const btn = $('update-toggle');
  const pop = $('update-popover');
  if (!btn || !pop) return;
  updatePopoverOpen = true;
  const box = btn.getBoundingClientRect();
  pop.style.top = `${Math.round(box.bottom + 8)}px`;
  pop.style.right = `${Math.max(8, Math.round((window.innerWidth || 0) - box.right))}px`;
  pop.hidden = false;
  btn.setAttribute('aria-expanded', 'true');
  renderUpdatePopover((lastStatus && lastStatus.updates) || {});
  const first = pop.querySelector('button');
  if (first) first.focus();
}

function closeUpdatePopover(returnFocus) {
  const btn = $('update-toggle');
  const pop = $('update-popover');
  updatePopoverOpen = false;
  if (pop) pop.hidden = true;
  if (btn) {
    btn.setAttribute('aria-expanded', 'false');
    if (returnFocus) btn.focus();
  }
}

function wireUpdateControl() {
  const btn = $('update-toggle');
  if (btn) {
    btn.addEventListener('click', () => {
      if (updatePopoverOpen) closeUpdatePopover(true);
      else openUpdatePopover();
    });
  }
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && updatePopoverOpen) closeUpdatePopover(true);
  });
  document.addEventListener('click', (e) => {
    const pop = $('update-popover');
    if (updatePopoverOpen && pop && !pop.contains(e.target) && btn && !btn.contains(e.target)) {
      closeUpdatePopover(false);
    }
  });
  /* A connection change only redraws: it never checks. */
  const redraw = () => {
    renderUpdateControl(lastStatus);
    if (lastStatus) renderUpdatesCard(lastStatus);
  };
  window.addEventListener('online', redraw);
  window.addEventListener('offline', redraw);
  window.addEventListener('pywebviewready', sendUiReady);
}

/* The window has loaded: a version being verified after an update may finish. */
function sendUiReady() {
  const bridge = nativeBridge();
  if (uiReadySent || !bridge || !bridge.ui_ready) return;
  uiReadySent = true;
  Promise.resolve(bridge.ui_ready())
    .then((result) => { if (result && result.committed) return loadStatus(); })
    .catch(() => {});
}

function showUpdateNotice(u) {
  const n = u && u.notice;
  if (!n || updateNoticeShown) return;
  updateNoticeShown = true;
  if (n.kind === 'updated') {
    notice(`Refinix was updated to ${n.to}.`, 'ok',
           'Your conversations, documents and models were kept. The previous version is '
           + 'kept in Settings → Updates for going back.');
  } else {
    notice(n.kind === 'rolled_back' ? 'The update did not complete.' : 'The update was not installed.',
           'warn', n.detail || '');
  }
  postJson('/v1/updates/acknowledge', {}).catch(() => {});
}

function afterStatus(s) {
  renderUpdateControl(s);
  showUpdateNotice(s && s.updates);
  sendUiReady();
  const u = (s && s.updates) || {};
  const running = (u.download && u.download.state === 'running')
    || (u.install && u.install.state === 'preparing');
  if (running && !updatePollTimer) {
    updatePollTimer = setTimeout(() => {
      updatePollTimer = null;
      loadStatus().catch(() => {});
    }, 700);
  }
}

async function checkForUpdates(source) {
  if (updateBusy) return;
  setUpdateBusy('checking');
  try {
    await postJson(source === 'folder' ? '/v1/updates/check-folder' : '/v1/updates/check', {});
  } catch (err) {
    // The coordinator records why; the card and panel show it after reloading.
  } finally {
    await loadStatus().catch(() => {});
    setUpdateBusy('');
  }
}

async function updateStep(path, poll) {
  if (updateBusy) return;
  const d = lastStatus && lastStatus.updates && lastStatus.updates.download;
  if (path === '/v1/updates/download' && d
      && (d.state === 'running' || verifiedForOffer(d, lastStatus.updates.offer))) return;
  setUpdateBusy(path === '/v1/updates/cancel-install' ? 'cancelling-install'
    : path === '/v1/updates/cancel' ? 'cancelling' : 'downloading');
  try {
    await postJson(path, {});
  } catch (err) {
    notice('That update step did not complete.', 'error', err.message);
  } finally {
    await loadStatus().catch(() => {});
    setUpdateBusy('');
  }
}

/* Ubuntu .deb: the administrator-password admission on its own. A dismissed
   prompt leaves the download as it was: downloaded, not prepared. */
async function waitForPreparation(limit) {
  let warned = false;
  for (let i = 0; i < limit; i++) {
    await new Promise(resolve => setTimeout(resolve, 500));
    try {
      const status = await loadStatus();
      const install = status?.updates?.install;
      if (install?.state && install.state !== 'preparing') return status.updates;
    } catch (err) {
      if (!warned) notice('Preparation status unknown. Checking again.', 'warn', err.message);
      warned = true;
    }
  }
  throw new Error('Check update status before trying again.');
}

async function prepareUpdate() {
  if (updateBusy) return;
  setUpdateBusy('preparing');
  try {
    await postJson('/v1/updates/prepare', {});
    const u = await waitForPreparation(1200);
    if (!u.install || u.install.state !== 'ready') {
      notice('The update was not prepared.', 'error',
             ((u.install && u.install.error) || 'It was not verified.')
             + ' It stays downloaded; nothing was installed.');
    }
  } catch (err) {
    notice('Preparation status unknown. Check for changes before retrying.', 'warn', err.message);
  } finally {
    await loadStatus().catch(() => {});
    setUpdateBusy('');
  }
}

/* Prepare (verify again offline and expand beside the app), then hand over to
   the window, which drains work, keeps the data, closes and reopens. */
async function installAndRestart() {
  if (updateBusy) return;
  let u = (lastStatus && lastStatus.updates) || {};
  setUpdateBusy(u.install && u.install.state === 'ready' ? 'installing' : 'preparing');
  let closing = false;
  try {
    if (!u.install || u.install.state !== 'ready') {
      await postJson('/v1/updates/prepare', {});
      u = await waitForPreparation(600);
      if (!u.install || u.install.state !== 'ready') {
        notice('The update could not be prepared.', 'error',
               ((u.install && u.install.error) || 'It was not verified.') + ' Nothing was changed.');
        return;
      }
    }
    setUpdateBusy('installing');
    const result = await nativeBridge().install_update();
    closing = Boolean(result && result.installing);
    if (closing) return;                              // the window is closing
    if (result && result.error) notice('The update was not installed.', 'error', result.error);
  } catch (err) {
    notice('Installation status unknown. Check for changes before retrying.', 'warn', err.message);
  } finally {
    if (!closing) {
      await loadStatus().catch(() => {});
      setUpdateBusy('');
    }
  }
}

async function importUpdate() {
  if (updateBusy) return;
  setUpdateBusy('importing');
  try {
    const result = await nativeBridge().choose_update_bundle();
    if (result?.error) notice('That update was not imported.', 'error', result.error);
  } catch (err) {
    notice('That update was not imported.', 'error', err.message);
  } finally {
    await loadStatus().catch(() => {});
    setUpdateBusy('');
  }
}

/* One line per download or import: how far, or why it stopped. */
function provisioningLine(model, operation) {
  const line = document.createElement('p');
  line.className = 'provisioning-line';
  const verb = operation.kind === 'import' ? 'Importing' : 'Downloading';
  if (operation.state === 'queued') {
    line.textContent = `Waiting to start: ${operation.kind === 'import' ? 'imports' : 'downloads'} `
      + 'run one after another. ';
    const cancel = document.createElement('button');
    cancel.type = 'button';
    cancel.className = 'btn';
    cancel.textContent = 'Cancel';
    cancel.onclick = () => cancelProvisioning(model, cancel);
    line.append(cancel);
  } else if (operation.state === 'running') {
    const share = operation.bytes_total
      ? Math.floor((100 * operation.bytes_done) / operation.bytes_total) : 0;
    line.textContent = `${verb}${operation.file ? ` ${operation.file}` : ''}: `
      + `${gib(operation.bytes_done)} of ${gib(operation.bytes_total)} GB (${share}%). `;
    const cancel = document.createElement('button');
    cancel.type = 'button';
    cancel.className = 'btn';
    cancel.textContent = 'Cancel';
    cancel.onclick = () => cancelProvisioning(model, cancel);
    line.append(cancel);
  } else if (operation.state === 'failed') {
    line.textContent = `${verb} stopped: ${operation.error}`;
  } else if (operation.state === 'cancelled') {
    line.textContent = `${verb} cancelled. What was already downloaded is kept `
      + 'and checked again if you start it later.';
  } else {
    line.textContent = `${verb} finished; every file matched its checksum.`;
  }
  return line;
}

const postJson = (path, body) => api(path, {
  method: 'POST', headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
});

async function downloadModel(model, button) {
  button.disabled = true;
  try {
    const plan = await api(`/v1/model/plan?model=${encodeURIComponent(model)}`);
    if (!plan.enough_space) {
      notice('There is not enough free space for this model.', 'error',
             `About ${gib(plan.download_bytes)} GB, plus 1 GB to spare, is needed`
             + (plan.pending_bytes ? `, beside ${gib(plan.pending_bytes)} GB for models `
                + 'already chosen' : '')
             + `; ${gib(plan.free_bytes)} GB is free.`);
      return;
    }
    const files = plan.files.map(
      (f) => `• ${f.name}: ${gib(f.size)} GB, SHA-256 ${f.sha256}`).join('\n');
    const ok = window.confirm(
      `Download ${plan.display_name}?\n\n`
      + `From: ${plan.source}\n`
      + `Licence: ${plan.licence || 'not recorded'}\n`
      + `Revision: ${plan.revision || 'not recorded'}\n`
      + `To download: ${gib(plan.download_bytes)} GB`
      + (plan.already_staged_bytes
        ? ` (${gib(plan.already_staged_bytes)} GB is already here)` : '')
      + `\nSaved in: ${plan.location}\n\n${files}\n\n`
      + 'Each file is checked against its SHA-256 before it is used. You can '
      + 'cancel at any time.');
    if (!ok) return;
    await postJson('/v1/model/download', { model });
    await loadStatus();
  } catch (err) {
    notice('The download could not start.', 'error', err.message);
  } finally {
    button.disabled = false;
  }
}

async function importModel(model, button) {
  button.disabled = true;
  try {
    const result = await nativeBridge().choose_model_files(model);
    if (result?.error) notice('Those files could not be imported.', 'error', result.error);
    await loadStatus();
  } catch (err) {
    notice('Those files could not be imported.', 'error', err.message);
  } finally {
    button.disabled = false;
  }
}

async function cancelProvisioning(model, button) {
  button.disabled = true;
  try {
    await postJson('/v1/model/provisioning/cancel', { model });
    await loadStatus();
  } catch (err) {
    notice('That could not be cancelled.', 'error', err.message);
    button.disabled = false;
  }
}

/* Removal says what stops working first, and keeps everything written. */
async function removeModel(model, button) {
  button.disabled = true;
  try {
    const { impact } = await api(
      `/v1/model/impact?model=${encodeURIComponent(model)}`);
    const affected = impact.blocked_capabilities?.length
      ? `This stops: ${impact.blocked_capabilities.join(', ')}.\n\n` : '';
    const ok = window.confirm(
      `Remove ${model} from this computer?\n\n${affected}${impact.detail}\n\n`
      + 'Its files are deleted. Your chats, documents and history are kept.');
    if (!ok) return;
    await postJson('/v1/model/remove', { model });
    notice(`${model} was removed.`, 'ok');
    await loadStatus();
  } catch (err) {
    notice('The model could not be removed.', 'error', err.message);
  } finally {
    button.disabled = false;
  }
}

/* AF-007. Every value here is observed now or shown as unavailable. There is
 * no cached "last known healthy": a stale number displayed as current is the
 * fabricated health this card exists to avoid. */
function renderOthersCard(s, worker) {
  if (!$('c-others-facts')) return;
  /* Running work on other computers is post-Beta. An unfinished control must
   * not look functional, so the whole card stays hidden unless the coordinator
   * says the feature is switched on (development builds only). */
  const factsEl = $('c-others-facts');
  const card = factsEl.closest ? factsEl.closest('.card') : null;
  const meshOn = !!(s.features && s.features.mesh);
  if (card) card.hidden = !meshOn;
  if (!meshOn) return;
  const form = $('pair-form');
  const storeReady = !!(worker && worker.credential_store
                        && worker.credential_store.available);

  if (!worker) {
    chip($('c-others-chip'), 'unavailable', 'unknown');
    $('c-others-lead').textContent =
      'Refinix could not read the connection state, so nothing about another '
      + 'computer is shown.';
    facts($('c-others-facts'), [['Connected computers', null, 'not observed']]);
    return;
  }

  if (worker.identity_mismatch) {
    /* Never offered as "try again" or quietly answered locally: the worker
     * presented a different certificate, and that is what the operator has to
     * see. */
    chip($('c-others-chip'), 'identity changed', 'failed');
    $('c-others-lead').textContent =
      'The connected computer presented a different certificate than the one '
      + 'you confirmed. Refinix refused the connection and did not send your '
      + 'request anywhere.';
    facts($('c-others-facts'), [
      ['Status', 'refused — worker identity changed'],
      ['What Refinix did', 'nothing was sent; the request was not run elsewhere'],
      ['Fingerprint you confirmed', worker.relationship?.fingerprint || null,
       'not recorded'],
    ]);
    actions($('c-others-actions'), [
      { label: 'Disconnect this computer',
        run: () => revokePairing(worker.relationship.relationship_id) },
    ]);
    return;
  }

  if (!worker.paired) {
    chip($('c-others-chip'), 'none connected', 'unknown');
    $('c-others-lead').textContent = storeReady
      ? 'Refinix can share work with another computer you connect. None is '
        + 'connected, so everything runs here.'
      // The coordinator names this computer's own missing prerequisite.
      : 'Connecting another computer needs a protected credential store to '
        + 'hold its credential. '
        + ((worker.credential_store && worker.credential_store.detail)
          || 'It is not available here.')
        + ' Connecting is switched off.';
    facts($('c-others-facts'), [
      ['Connected computers', null, 'none'],
      ['This computer', `${s.node_id.slice(0, 8)} — the only one in use`],
      ['Where requests run', 'on this computer'],
    ]);
    actions($('c-others-actions'), storeReady
      ? [{ label: 'Connect a computer', run: () => { if (form) form.hidden = false; } }]
      : []);
    return;
  }

  const node = worker.node;
  const relationship = worker.relationship || {};
  const health = worker.health || 'unavailable';
  chip($('c-others-chip'), health, health === 'healthy' ? 'ok'
    : health === 'unavailable' ? 'failed' : 'attention');
  $('c-others-lead').textContent = worker.would_dispatch
    ? 'Chat requests run on the connected computer. If it stops answering, '
      + 'Refinix runs them here instead and says so.'
    : 'A computer is connected but is not taking work right now, so requests '
      + 'run here.';
  facts($('c-others-facts'), [
    ['Connected computer', relationship.display_name || relationship.address],
    ['Address', `${relationship.address}:${relationship.port}`],
    ['Certificate fingerprint', relationship.fingerprint],
    /* Missing measurements stay missing. `queue_depth` and the model are only
     * present when the worker actually reported them. */
    ['Model there', node?.models?.[0]?.model_id || null, 'not reported'],
    ['Waiting requests', node && node.queue_depth !== null && node.queue_depth !== undefined
      ? String(node.queue_depth) : null, 'not reported'],
    ['Last checked', node?.observed_at || null, 'not observed'],
    ['Where the next request runs', worker.route_reason],
  ]);
  actions($('c-others-actions'), [
    /* Explicit, never automatic: the self-test sends a real request to the
       connected computer and the model spends real time on it. */
    { label: 'Run distributed self-test', run: runSelftest },
    { label: 'Disconnect this computer',
      run: () => revokePairing(relationship.relationship_id) },
  ]);
}

/* The self-test goes down the ORDINARY request path — route choice, pinned
 * channel, durable receipt, executor, event replay. There is no bypass, so a
 * pass means that path works and not that a test helper does. */
async function runSelftest() {
  const box = $('c-selftest');
  const setNote = (text) => { if (box) box.textContent = text; };
  setNote('Sending one request to the connected computer…');
  let started;
  try {
    started = await api('/v1/worker/selftest', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: '{}',
    });
  } catch (error) {
    setNote(String(error.message || error));
    return;
  }
  for (let attempt = 0; attempt < 120; attempt += 1) {
    let result;
    try {
      result = await api(`/v1/worker/selftest?job_id=${started.job_id}`);
    } catch (error) {
      setNote(String(error.message || error));
      return;
    }
    if (result.finished) {
      renderSelftest(result);
      return;
    }
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
  setNote('The self-test did not finish within two minutes. Its record is in '
          + 'the Connection self-test conversation.');
}

/* Report what happened, including a fallback, rather than a pass/fail badge:
 * "it ran here instead" is the answer the operator most needs to see. */
function renderSelftest(result) {
  const box = $('c-selftest');
  if (!box) return;
  box.replaceChildren();
  const headline = document.createElement('p');
  headline.className = result.passed ? 'ok' : 'attention';
  headline.textContent = result.passed
    ? 'Passed. The request ran on the connected computer and came back.'
    : `Did not pass. The request ended as ${result.state}.`;
  box.append(headline);
  const list = document.createElement('dl');
  list.className = 'facts';
  for (const attempt of result.attempts) {
    const row = document.createElement('div');
    const key = document.createElement('dt');
    key.textContent = attempt.ran_remotely ? 'On the connected computer'
      : 'On this computer';
    row.append(key, cell(`${attempt.state} — ${attempt.route_reason}`));
    list.append(row);
  }
  const pod = document.createElement('div');
  const podKey = document.createElement('dt');
  podKey.textContent = 'Pod readiness';
  /* Deliberately unavailable: Refinix has no Kubernetes credential, and asking
     for one to fill in a row would be a larger permission than this needs. */
  pod.append(podKey, cell(result.pod_readiness, result.pod_readiness_note));
  list.append(pod);
  box.append(list);
}

async function revokePairing(relationshipId) {
  if (!relationshipId) return;
  await api('/v1/pair/revoke', {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ relationship_id: relationshipId }),
  });
  await loadStatus();
}

/* The form is submitted once. Nothing it holds is written to storage, and the
 * fields are cleared immediately: the pairing code is single-use and the
 * certificate is not the page's to keep. */
function wirePairForm() {
  const form = $('pair-form');
  if (!form) return;
  const cancel = $('pair-cancel');
  if (cancel) cancel.onclick = () => { form.hidden = true; form.reset(); };
  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    const note = $('pair-note');
    const payload = {
      address: $('pair-address').value.trim(),
      port: Number($('pair-port').value.trim()) || 30443,
      fingerprint: $('pair-fingerprint').value.trim(),
      certificate_pem: $('pair-certificate').value,
      pairing_code: $('pair-code').value.trim(),
    };
    try {
      await api('/v1/pair', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
      form.reset();
      form.hidden = true;
      await loadStatus();
    } catch (error) {
      if (note) note.textContent = String(error.message || error);
    } finally {
      $('pair-code').value = '';
      $('pair-certificate').value = '';
    }
  });
}

function renderWorkCard(s, jobs) {
  if (!$('c-work-list')) return;
  const running = jobs.filter((j) => ACTIVE_STATES.includes(j.state));
  chip($('c-work-chip'), running.length ? `${running.length} running` : 'nothing running',
       running.length ? 'running' : 'unknown');
  $('c-work-lead').textContent = running.length
    ? 'These requests are running on this computer now.'
    : 'Nothing is running. Recent requests are listed under Advanced.';
  const host = $('c-work-list');
  host.replaceChildren();
  for (const job of running) {
    const li = document.createElement('li');
    const text = document.createElement('span');
    const name = document.createElement('span');
    name.className = 'w-name';
    name.textContent = job.original_request.slice(0, 80);
    const detail = document.createElement('span');
    detail.className = 'w-detail';
    detail.textContent = `started ${job.created_at.slice(11, 19)}`;
    text.append(name, detail);
    const evidence = document.createElement('button');
    evidence.type = 'button';
    evidence.className = 'btn btn-proof';
    evidence.textContent = 'Proof';
    evidence.onclick = () => { showProof(job.job_id).catch(() => {}); };
    const stop = document.createElement('button');
    stop.type = 'button';
    stop.className = 'btn btn-stop';
    stop.textContent = 'Stop';
    stop.onclick = async () => {
      stop.disabled = true;
      stop.textContent = 'Stopping…';
      try {
        await api('/v1/cancel', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ job_id: job.job_id }),
        });
      } catch (err) {
        notice('That request could not be stopped.', 'error', err.message);
        stop.disabled = false;
        stop.textContent = 'Stop';
      }
      loadStatus().catch(() => {});
    };
    li.append(text, evidence, stop);
    host.append(li);
  }
  actions($('c-work-actions'), [
    { label: 'View work', run: () => { location.href = '/'; } },
    { label: 'Refresh', run: () => loadStatus().catch(() => {}) },
  ]);
}

/* AF-014 Proof Card.
 *
 * The page renders exactly what the coordinator returned and adds nothing.
 * Every row carries the source the backend stated, and a value the backend
 * reported as absent is shown as unavailable WITH that reason — never as 0,
 * "no", "healthy" or an empty row. A card that claimed more than the record
 * behind it would be the specific failure AF-014 exists to prevent.
 */
async function showProof(jobId) {
  const host = $('c-proof');
  if (!host) return;
  host.hidden = false;
  host.replaceChildren();
  let card;
  try {
    card = await api(`/v1/proof?job_id=${encodeURIComponent(jobId)}`);
  } catch (err) {
    const failed = document.createElement('p');
    failed.className = 'unavailable';
    failed.textContent = `No proof could be read for this job: ${err.message}`;
    host.append(failed);
    return;
  }
  renderProofCard(card);
}

/* One Proof row. The source is rendered for EVERY value, not only for a
 * missing one: "runtime 4200 ms" and "runtime 4200 ms, from coordinator
 * SQLite" are different claims, and AF-014 requires the second. `kv` shows a
 * note only when the value is absent, which is right for a status card and
 * wrong here. */
function proofRow(target, label, value, source) {
  const row = document.createElement('div');
  const key = document.createElement('dt');
  key.textContent = label;
  const body = cell(value, source);
  const origin = document.createElement('span');
  origin.className = 'proof-source';
  /* An absent value already reads as its own reason, so repeating the source
     under it would say the same sentence twice. */
  origin.textContent = (value === null || value === undefined || value === '')
    ? '' : ` — source: ${source}`;
  body.append(origin);
  row.append(key, body);
  target.append(row);
}

function renderProofCard(card) {
  const host = $('c-proof');
  if (!host) return;
  host.hidden = false;
  host.replaceChildren();

  const heading = document.createElement('h3');
  heading.textContent = `Proof — ${card.task_type} job, ${card.state}`;
  host.append(heading);

  for (const entry of card.attempts) {
    const proof = entry.proof;
    const block = document.createElement('section');
    block.className = 'proof-attempt';
    const title = document.createElement('h4');
    title.textContent = `${entry.where} — attempt ${proof.attempt_id.slice(0, 8)}`;
    block.append(title);

    const facts = document.createElement('dl');
    facts.className = 'facts';
    const rows = [
      ['Ran on', entry.where, entry.sources.state],
      ['State', entry.state, entry.sources.state],
      ['Why here', entry.route_reason, entry.sources.route_reason],
      ['Model', proof.model ? proof.model.model_id : null, entry.sources.model],
      ['Model manifest', proof.model ? proof.model.manifest_sha256 : null,
       entry.sources.model],
      ['Queue time', proof.queue_ms === null ? null : `${proof.queue_ms} ms`,
       entry.sources.queue_ms],
      ['Runtime', proof.runtime_ms === null ? null : `${proof.runtime_ms} ms`,
       entry.sources.runtime_ms],
      ['Validation',
       proof.validation === 'unavailable' ? null : proof.validation,
       entry.sources.validation],
      ['Pod', proof.pod ? `${proof.pod.pod_name} (${proof.pod.pod_uid})` : null,
       entry.sources.pod],
      ['Pod image', proof.pod ? proof.pod.image_digest : null, entry.sources.pod],
      ['Approval', proof.approval_id, entry.sources.approval],
      // Observed counts only when an observer recorded this attempt; the
      // source line says what was and was not watched.
      ['Network', proof.network && proof.network.observer
        ? `${proof.network.public_outbound_flows} public, `
          + `${proof.network.trusted_lan_connections} local-network connection(s) observed`
        : null, entry.sources.network],
    ];
    for (const [label, value, source] of rows) proofRow(facts, label, value, source);
    block.append(facts);

    if (proof.artifacts.length) {
      const list = document.createElement('ul');
      list.className = 'proof-artifacts';
      for (const artifact of proof.artifacts) {
        const li = document.createElement('li');
        li.textContent = `${artifact.media_type} — ${artifact.size_bytes} bytes, `
          + `SHA-256 ${artifact.sha256.slice(0, 16)}…`;
        list.append(li);
      }
      block.append(list);
    }
    if (proof.citations.length) {
      const list = document.createElement('ul');
      list.className = 'proof-citations';
      for (const citation of proof.citations) {
        const li = document.createElement('li');
        li.textContent = `page ${citation.page} — ${citation.quote}`;
        list.append(li);
      }
      block.append(list);
    }
    if (entry.validation_detail) {
      const detail = entry.validation_detail;
      const pre = document.createElement('p');
      pre.className = 'proof-validation';
      pre.textContent = `${detail.command.join(' ')} → exit `
        + `${detail.exit_status === null ? 'unavailable' : detail.exit_status}`;
      block.append(pre);
    }
    host.append(block);
  }

  const note = document.createElement('p');
  note.className = 'proof-note';
  note.textContent = card.evidence_note;
  host.append(note);
  const network = document.createElement('p');
  const observed = card.attempts.some((a) => a.proof.network && a.proof.network.observer);
  network.className = observed ? 'proof-note' : 'unavailable';
  network.textContent = card.network;
  host.append(network);
}

function renderCapabilityCard(s) {
  const host = $('c-cap-list');
  if (!host) return;
  const ready = s.capabilities.filter((c) => c.state === 'available').length;
  chip($('c-cap-chip'), `${ready} of ${s.capabilities.length} ready`,
       ready ? 'enforced' : 'unknown');
  host.replaceChildren();
  for (const cap of s.capabilities) {
    const li = document.createElement('li');
    const text = document.createElement('span');
    const name = document.createElement('span');
    name.className = 'c-name';
    name.textContent = cap.name;
    const detail = document.createElement('span');
    detail.className = 'c-detail';
    detail.textContent = cap.state === 'available' ? cap.summary : cap.detail;
    text.append(name, detail);
    const state = document.createElement('span');
    state.className = 'chip chip-' + (cap.state === 'available' ? 'enforced'
      : cap.state === 'blocked' ? 'caution' : 'unknown');
    state.textContent = cap.state === 'available' ? 'ready'
      : cap.state === 'blocked' ? 'needs setup' : 'not built yet';
    li.append(text, state);
    host.append(li);
  }
}

/* ---- Advanced: the activity charts ------------------------------------ *
 *
 * Three charts drawn from records the coordinator already keeps, not from
 * anything measured for the sake of a picture:
 *
 *   reply time    updated_at - created_at per job. The one number on this
 *                 page a person running a model locally actually wants.
 *   by hour       created_at bucketed into the 24 hours of local time.
 *   outcomes      jobs_by_state, which is the authoritative all-time count —
 *                 the job LIST is a recent window, so the two are not the
 *                 same population and the captions say which is which.
 *
 * Hand-drawn: bars in CSS so their labels stay crisp at any width, and the
 * donut in SVG because an arc is not a box. No chart library is fetched —
 * this application makes no network request outside 127.0.0.1.
 */

const SVG_NS = 'http://www.w3.org/2000/svg';

/* Local wall-clock, to agree with the by-hour chart. Slicing the ISO string
   shows UTC, which is a different clock from the one the reader is on. */
function fmtClock(iso) {
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso).slice(11, 19);
  const pad = (n) => String(n).padStart(2, '0');
  return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

function fmtSecs(s) {
  if (s < 1) return '<1s';
  if (s < 60) return Math.round(s) + 's';
  const m = Math.floor(s / 60);
  const rest = Math.round(s % 60);
  return rest ? `${m}m ${rest}s` : `${m}m`;
}

function chartHead(title, sub) {
  const cap = document.createElement('figcaption');
  const t = document.createElement('span');
  t.className = 'chart-title';
  t.textContent = title;
  const s = document.createElement('span');
  s.className = 'chart-sub';
  s.textContent = sub;
  cap.append(t, s);
  return cap;
}

function chartEmpty(text) {
  const p = document.createElement('p');
  p.className = 'chart-empty unavailable';
  p.textContent = text;
  return p;
}

function chartFoot(pairs) {
  const ul = document.createElement('ul');
  ul.className = 'chart-foot';
  for (const [name, value] of pairs) {
    const li = document.createElement('li');
    const n = document.createElement('span');
    n.textContent = name;
    const v = document.createElement('b');
    v.textContent = value;
    li.append(n, v);
    ul.append(li);
  }
  return ul;
}

/* How long each job took, oldest at the left so the row reads as time. */
function renderDurationChart(host, jobs) {
  if (!host) return;
  host.replaceChildren();
  const rows = (jobs || [])
    .map((j) => ({
      secs: (Date.parse(j.updated_at) - Date.parse(j.created_at)) / 1000,
      state: j.state,
      request: j.original_request || '',
    }))
    .filter((r) => Number.isFinite(r.secs) && r.secs >= 0)
    .reverse();

  host.append(chartHead('Reply time',
    rows.length ? `${rows.length} recent jobs, oldest first` : 'nothing recorded'));
  if (!rows.length) {
    host.append(chartEmpty('no job has run on this computer yet'));
    return;
  }

  const secs = rows.map((r) => r.secs);
  const max = Math.max(...secs, 1);
  const sorted = [...secs].sort((a, b) => a - b);
  const mid = sorted.length / 2;
  const median = sorted.length % 2
    ? sorted[Math.floor(mid)]
    : (sorted[mid - 1] + sorted[mid]) / 2;

  const plot = document.createElement('div');
  plot.className = 'plot';

  const rule = document.createElement('span');
  rule.className = 'plot-rule';
  rule.style.bottom = (median / max * 100).toFixed(2) + '%';
  const tag = document.createElement('i');
  tag.textContent = 'median ' + fmtSecs(median);
  rule.append(tag);

  const bars = document.createElement('div');
  bars.className = 'bars';
  for (const r of rows) {
    const bar = document.createElement('span');
    bar.className = 'bar';
    bar.dataset.state = r.state;
    /* A job that finished inside a second is still a job that ran, so it keeps
       a visible stub rather than collapsing to nothing. */
    bar.style.height = Math.max(3, r.secs / max * 100).toFixed(2) + '%';
    bar.title = `${fmtSecs(r.secs)} · ${r.state}\n${r.request.slice(0, 120)}`;
    bars.append(bar);
  }

  plot.append(bars, rule);
  host.append(plot, chartFoot([
    ['median', fmtSecs(median)],
    ['slowest', fmtSecs(max)],
  ]));
}

/* When this computer was working, over the 24 hours of local time. */
function renderHourChart(host, jobs) {
  if (!host) return;
  host.replaceChildren();
  const buckets = new Array(24).fill(0);
  let counted = 0;
  for (const j of jobs || []) {
    const d = new Date(j.created_at);
    if (Number.isNaN(d.getTime())) continue;
    buckets[d.getHours()] += 1;
    counted += 1;
  }

  host.append(chartHead('By hour',
    counted ? `${counted} recent jobs, local time` : 'nothing recorded'));
  if (!counted) {
    host.append(chartEmpty('no job has run on this computer yet'));
    return;
  }

  const max = Math.max(...buckets, 1);
  const plot = document.createElement('div');
  plot.className = 'plot';
  const bars = document.createElement('div');
  bars.className = 'bars bars-tight';
  buckets.forEach((n, hour) => {
    const bar = document.createElement('span');
    bar.className = 'bar';
    /* An empty hour is drawn as an empty hour. A minimum bar height here
       would invent activity that did not happen, so zero gets no bar and the
       axis underneath carries the position. */
    bar.style.height = n ? Math.max(6, n / max * 100).toFixed(2) + '%' : '0';
    bar.title = `${String(hour).padStart(2, '0')}:00 — ${n} job${n === 1 ? '' : 's'}`;
    bars.append(bar);
  });
  plot.append(bars);

  const axis = document.createElement('div');
  axis.className = 'plot-axis';
  for (const label of ['00', '06', '12', '18', '24']) {
    const s = document.createElement('span');
    s.textContent = label;
    axis.append(s);
  }

  const busiest = buckets.indexOf(max);
  host.append(plot, axis, chartFoot([
    ['busiest', `${String(busiest).padStart(2, '0')}:00`],
    ['peak', `${max} job${max === 1 ? '' : 's'}`],
  ]));
}

/* Outcomes, as a share of everything this workspace has ever run. */
function renderOutcomeDonut(host, byState) {
  if (!host) return;
  host.replaceChildren();
  const rows = Object.entries(byState || {})
    .map(([state, n]) => [state, Number(n) || 0])
    .filter(([, n]) => n > 0);
  const total = rows.reduce((sum, [, n]) => sum + n, 0);

  host.append(chartHead('Outcomes', total ? `${total} jobs, all time` : 'nothing recorded'));
  if (!total) {
    host.append(chartEmpty('no job has run on this computer yet'));
    return;
  }

  const R = 40;
  const CIRC = 2 * Math.PI * R;
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 0 100 100');
  svg.setAttribute('class', 'donut');
  svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label',
    rows.map(([s, n]) => `${n} ${s}`).join(', '));

  const track = document.createElementNS(SVG_NS, 'circle');
  track.setAttribute('cx', '50');
  track.setAttribute('cy', '50');
  track.setAttribute('r', String(R));
  track.setAttribute('class', 'donut-track');
  svg.append(track);

  let offset = 0;
  for (const [state, n] of rows) {
    const len = n / total * CIRC;
    const arc = document.createElementNS(SVG_NS, 'circle');
    arc.setAttribute('cx', '50');
    arc.setAttribute('cy', '50');
    arc.setAttribute('r', String(R));
    arc.setAttribute('class', 'donut-arc');
    arc.setAttribute('data-state', state);
    /* A hair of gap between arcs so two neighbours never read as one. */
    arc.setAttribute('stroke-dasharray', `${Math.max(0, len - 1)} ${CIRC - len + 1}`);
    arc.setAttribute('stroke-dashoffset', String(-offset));
    const title = document.createElementNS(SVG_NS, 'title');
    title.textContent = `${state}: ${n}`;
    arc.append(title);
    svg.append(arc);
    offset += len;
  }

  const wrap = document.createElement('div');
  wrap.className = 'donut-wrap';
  const mid = document.createElement('div');
  mid.className = 'donut-mid';
  const done = rows.reduce((n, [s, c]) => n + (s === 'completed' ? c : 0), 0);
  const pct = document.createElement('b');
  pct.textContent = Math.round(done / total * 100) + '%';
  const cap = document.createElement('span');
  cap.textContent = 'completed';
  mid.append(pct, cap);
  wrap.append(svg, mid);

  const legend = document.createElement('ul');
  legend.className = 'donut-legend';
  for (const [state, n] of rows) {
    const li = document.createElement('li');
    const sw = document.createElement('span');
    sw.className = 'sw';
    sw.dataset.state = state;
    const nm = document.createElement('span');
    nm.textContent = state;
    const num = document.createElement('b');
    num.textContent = String(n);
    li.append(sw, nm, num);
    legend.append(li);
  }
  host.append(wrap, legend);
}

/* ---- Advanced panel readouts ----------------------------------------- *
 *
 * Four of these draw rather than list. Nothing here invents a value: each one
 * renders numbers the coordinator already publishes, and says so plainly when
 * a number is missing instead of drawing an empty shape as if it were zero.
 */

/* Whether the engine answered is the first thing anyone opening this panel
   wants to know, and a dot carries it faster than a row of text can. */
function renderProbeLine(host, r) {
  if (!host) return;
  host.replaceChildren();
  const dot = document.createElement('span');
  dot.className = 'probe-dot';
  dot.dataset.state = r.reachable ? 'up' : 'down';
  const text = document.createElement('span');
  text.textContent = r.reachable
    ? `answering on ${r.endpoint}`
    : `no answer from ${r.endpoint}`;
  host.append(dot, text);
}

/* The installed models as tags, with the configured one marked. A comma-joined
   string of model ids was the single worst offender for mid-word wrapping. */
function renderModelTags(host, configured, installed) {
  if (!host) return;
  host.replaceChildren();
  if (!installed || !installed.length) {
    const li = document.createElement('li');
    li.className = 'unavailable';
    li.textContent = 'the runtime did not answer';
    host.append(li);
    return;
  }
  for (const name of installed) {
    const li = document.createElement('li');
    li.className = 'tag';
    li.textContent = name;
    if (name === configured) {
      li.dataset.current = 'true';
      li.title = 'the configured model';
    }
    host.append(li);
  }
}

/* The context window as one bar. The remainder past the conversation budget
   and the reply allowance is DRAWN, not dropped: it is the part of the window
   the contract holds back, and leaving it out would make the two published
   numbers look like they filled the window when they do not. */
function renderBudget(host, c) {
  if (!host) return;
  host.replaceChildren();
  const win = Number(c && c.window_tokens) || 0;
  if (!win) {
    const p = document.createElement('figcaption');
    p.className = 'unavailable';
    p.textContent = 'no window reported';
    host.append(p);
    return;
  }
  const budget = Math.max(0, Number(c.conversation_budget_tokens) || 0);
  const reply = Math.max(0, Number(c.reply_allowance_tokens) || 0);
  const held = Math.max(0, win - budget - reply);

  const cap = document.createElement('figcaption');
  cap.textContent = `${win.toLocaleString()} token window`;

  const bar = document.createElement('div');
  bar.className = 'budget-bar';
  const legend = document.createElement('ul');
  legend.className = 'budget-legend';

  for (const [kind, label, tokens] of [
    ['budget', 'conversation', budget],
    ['reply', 'reply allowance', reply],
    ['held', 'held back', held],
  ]) {
    if (!tokens) continue;
    const seg = document.createElement('span');
    seg.className = 'budget-seg';
    seg.dataset.kind = kind;
    seg.style.width = (tokens / win * 100).toFixed(2) + '%';
    seg.title = `${label}: ${tokens.toLocaleString()} tokens`;
    bar.append(seg);

    const li = document.createElement('li');
    const sw = document.createElement('span');
    sw.className = 'sw';
    sw.dataset.kind = kind;
    const nm = document.createElement('span');
    nm.textContent = label;
    const nu = document.createElement('b');
    nu.textContent = tokens.toLocaleString();
    li.append(sw, nm, nu);
    legend.append(li);
  }
  host.append(cap, bar, legend);
}

/* The state of a job, in the chip vocabulary the rest of the product uses. */
function jobChipClass(state) {
  if (state === 'completed') return 'chip-enforced';
  if (state === 'failed' || state === 'interrupted') return 'chip-fault';
  if (state === 'cancelled') return 'chip-unknown';
  if (state === 'running') return 'chip-observed';
  return 'chip-caution';
}

function renderAdvanced(s, jobs) {
  if (!$('kv-runtime')) return;
  const r = s.runtime;
  renderProbeLine($('probe-line'), r);
  kv($('kv-runtime'), [
    ['server version', r.server_version, r.error || 'no server answered'],
    ['loaded model', r.loaded && r.loaded.model, 'nothing resident'],
    ['resident bytes', r.loaded && r.loaded.size_bytes, 'not reported'],
    ['GPU bytes', r.loaded && r.loaded.size_vram_bytes, 'not reported'],
    ['probe error', r.error, 'none'],
  ]);
  renderModelTags($('model-tags'), s.model_configured, r.models);
  kv($('kv-models'), [
    ['configured', s.model_configured],
    ['num_ctx', s.bounded.num_ctx],
    ['num_predict', s.bounded.num_predict],
    ['thinking', s.bounded.think ? 'on' : 'off (required for this model)'],
  ]);
  renderBudget($('budget'), s.context);
  kv($('kv-context'), [
    ['counting method', s.context.counting_method],
    ['policy', s.context.policy],
  ]);
  kv($('kv-contract'), [
    ['contract version', s.contract_version],
    ['contract status', s.contract_status],
    ['bind', s.bind + ' only'],
    ['node', s.node_id],
    ['workspace', s.workspace_id],
  ]);
  const shell = s.desktop || {};
  kv($('kv-shell'), [
    ['window toolkit', shell.shell, 'not started from the desktop shell'],
    ['platform', shell.platform, 'not reported'],
    ['packaged application', shell.shell ? (shell.packaged ? 'yes' : 'no') : null,
     'not reported'],
    ['port', shell.port, 'not reported'],
    ['reused a running coordinator', shell.shell
      ? (shell.reused_coordinator ? 'yes' : 'no') : null, 'not reported'],
    ['engine started by Refinix', shell.shell
      ? (shell.engine_started_by_refinix ? 'yes' : 'no') : null, 'not reported'],
  ]);
  kv($('kv-restart'), [
    ['jobs repaired on start', s.repaired_on_start],
    ['method', 'attempts left executing become interrupted with a typed reason'],
  ]);
  renderDurationChart($('chart-duration'), jobs);
  renderHourChart($('chart-hours'), jobs);
  renderOutcomeDonut($('chart-outcomes'), s.jobs_by_state);
  kv($('kv-unavailable'), Object.entries(s.unavailable).map(([k, v]) => [k, null, v]));
  const ul = $('job-list');
  if (ul) {
    ul.replaceChildren();
    if (!jobs.length) {
      const li = document.createElement('li');
      li.className = 'unavailable';
      li.textContent = 'no jobs recorded yet';
      ul.append(li);
    }
    for (const j of jobs.slice(0, 12)) {
      const li = document.createElement('li');
      const state = document.createElement('span');
      state.className = 'chip ' + jobChipClass(j.state);
      state.textContent = j.state;
      /* The full request stays in the title; the row itself truncates in CSS
         rather than being cut at 60 characters, so widening the window shows
         more of it instead of the same clipped string. */
      const text = document.createElement('span');
      text.className = 'job-text';
      text.textContent = j.original_request;
      text.title = j.original_request;
      const time = document.createElement('time');
      time.textContent = fmtClock(j.created_at);
      time.dateTime = j.created_at;
      li.append(state, text, time);
      ul.append(li);
    }
  }
  const stamp = $('refreshed');
  if (stamp) stamp.textContent = 'read at ' + new Date().toTimeString().slice(0, 8);
}

let statusGeneration = 0;
async function loadStatus() {
  const generation = ++statusGeneration;
  const settings = $('c-computer-facts');
  let s, jobs, worker = null;
  try {
    s = await api('/v1/status');
    if (generation !== statusGeneration) return null;
    if (settings) {
      ({ jobs } = await api('/v1/jobs'));
      if (generation !== statusGeneration) return null;
      if (s.features?.mesh) worker = await api('/v1/worker');
      if (generation !== statusGeneration) return null;
    }
  } catch (err) {
    if (generation !== statusGeneration) return null;
    const stamp = $('refreshed');
    if (stamp) stamp.textContent = 'Refresh failed — displayed information may be stale';
    throw err;
  }
  lastStatus = s;
  capabilities = s.capabilities || capabilities;
  if (Array.isArray(s.models)) {
    models = s.models;
    modelSelections = s.model_selections || modelSelections;
    modelChoices = s.model_choices || modelChoices;
    renderModelPill();
  }
  renderReadyLine(s);
  renderSetupAction(s);
  openSetupOnce(s);
  renderSkill();
  afterStatus(s);
  if ($('kv-unavailable') && !$('c-cap-list')) {
    // Chat's Details rail carries the same "not observed" list.
    kv($('kv-unavailable'), Object.entries(s.unavailable).map(([k, v]) => [k, null, v]));
  }
  if (!settings) return s;
  renderOverview(s);
  renderComputerCard(s);
  renderEngineCard(s);
  renderModelsCard(s);
  renderModelChoiceNote(s);
  renderOllamaLine(s);
  renderUpdatesCard(s);
  renderOthersCard(s, worker);
  renderWorkCard(s, jobs);
  renderCapabilityCard(s);
  renderAdvanced(s, jobs);
  return s;
}

/* ----------------------------------------------------------------- boot -- */

/* Everything the composer adds: the + menu, file selection, drag-and-drop and
 * the keyboard path for the skill label. */
function wireComposer() {
  const box = $('composer-box');
  const hint = $('drop-hint');
  const input = $('input');

  $('plus-btn').addEventListener('click', (e) => {
    e.stopPropagation();
    if (plusMenu) { closePlusMenu(); return; }
    openPlusMenu();
  });

  const fileInput = $('file-input');
  fileInput.addEventListener('change', () => {
    if (fileInput.files.length) stageFiles(fileInput.files);
    fileInput.value = '';                  // the same file can be chosen again
  });

  let dragDepth = 0;
  const setDrag = (on) => {
    box.dataset.drag = String(on);
    hint.hidden = !on;
  };
  for (const type of ['dragenter', 'dragover']) {
    box.addEventListener(type, (e) => {
      if (!Array.from(e.dataTransfer?.types || []).includes('Files')) return;
      e.preventDefault();
      if (type === 'dragenter') dragDepth += 1;
      setDrag(true);
    });
  }
  box.addEventListener('dragleave', () => {
    dragDepth = Math.max(0, dragDepth - 1);
    if (!dragDepth) setDrag(false);
  });
  box.addEventListener('drop', (e) => {
    if (!e.dataTransfer || !e.dataTransfer.files.length) return;
    e.preventDefault();
    dragDepth = 0;
    setDrag(false);
    stageFiles(e.dataTransfer.files);
  });
  // A file dropped anywhere else must not navigate the window away.
  for (const type of ['dragover', 'drop']) {
    window.addEventListener(type, (e) => {
      if (Array.from(e.dataTransfer?.types || []).includes('Files')) e.preventDefault();
    });
  }

  const pill = $('model-pill');
  if (pill) {
    pill.addEventListener('click', (e) => {
      e.stopPropagation();
      if (modelPopover) closeModelPopover(true);
      else openModelPopover();
    });
  }

  $('skill-name').addEventListener('click', openPlusMenu);
  $('skill-remove').addEventListener('click', () => { chooseSkill(null); });
  $('skill-chip').addEventListener('keydown', (e) => {
    if (e.key === 'Backspace' || e.key === 'Delete') {
      e.preventDefault();
      chooseSkill(null);
    }
  });
  // Backspace at the very start of an empty request removes the label, the
  // way a token in a recipient field behaves.
  input.addEventListener('keydown', (e) => {
    if (e.key !== 'Backspace' || !selectedSkill()) return;
    if (input.selectionStart === 0 && input.selectionEnd === 0) {
      e.preventDefault();
      $('skill-name').focus();
    }
  });
}

function connect() {
  const es = new EventSource('/v1/events');
  es.onopen = async () => {
    const id = activeJob;
    if (!id) connectionLost = false;
    await replayEvents();
    if (activeJob === id && !connectionLost) setJobChip(jobState);
  };
  es.onmessage = (m) => { try { onEvent(JSON.parse(m.data)); } catch (_) {} };
  es.onerror = () => {
    connectionLost = true;
    setJobChip('connection_lost_status_unknown');
  };
}

let connectionLost = false;
let sending = false;

/* ---- theme, the surface menu and the conversation search ------------- *
 *
 * Three surfaces share one header control, so the theme lives beside the panel
 * wiring rather than on any one page. Each page's inline boot script has
 * already resolved the attribute before the first paint; this keeps the button
 * in step with it, records a change, and stops following the machine once
 * someone has stated a preference.
 */
const THEME_KEY = 'refinix.theme';
const SYSTEM_DARK = window.matchMedia('(prefers-color-scheme: dark)');

function storedTheme() {
  try { return localStorage.getItem(THEME_KEY); } catch (_) { return null; }
}

function currentTheme() {
  return document.documentElement.dataset.theme
    || (SYSTEM_DARK.matches ? 'dark' : 'light');
}

function applyTheme(mode, animate) {
  const root = document.documentElement;
  /* A token swap must not transition — see the note in app.css. The attribute
     is dropped two frames later, so ordinary interaction keeps its motion and
     the swap itself lands in one paint. */
  if (animate) {
    root.setAttribute('data-theme-switching', '');
    requestAnimationFrame(() => requestAnimationFrame(
      () => root.removeAttribute('data-theme-switching')));
  }
  root.dataset.theme = mode;
  const btn = $('theme-toggle');
  if (!btn) return;
  const dark = mode === 'dark';
  /* The label names the state first and the action second, because the icon
     shows the state and a label that contradicted it would be worse than
     none. */
  const label = dark ? 'Dark mode is on. Switch to light mode.'
                     : 'Light mode is on. Switch to dark mode.';
  btn.setAttribute('aria-label', label);
  btn.setAttribute('aria-pressed', String(dark));
  btn.title = label;
}

/* CSS can reserve a scrollbar gutter but cannot name its width, and the
   composer needs the same one the conversation reserves. Measured from the
   scroller itself, so an overlay-scrollbar platform correctly reports zero. */
function syncScrollGutter() {
  const thread = $('thread');
  if (!thread) return;
  const reserved = thread.offsetWidth - thread.clientWidth;
  document.documentElement.style.setProperty(
    '--scroll-gutter', (reserved / 2).toFixed(2) + 'px');
}

function wireTheme() {
  applyTheme(currentTheme(), false);
  const btn = $('theme-toggle');
  if (btn) {
    btn.addEventListener('click', () => {
      const next = currentTheme() === 'dark' ? 'light' : 'dark';
      applyTheme(next, true);
      try { localStorage.setItem(THEME_KEY, next); } catch (_) {}
    });
  }
  SYSTEM_DARK.addEventListener('change', (e) => {
    if (!storedTheme()) applyTheme(e.matches ? 'dark' : 'light', true);
  });
}

/* The field is folded away until you ask for it: the icon in the heading is
   the whole control when you are not searching. Closing it clears the term, so
   the list you are left looking at is never a filtered one with no visible
   reason for being short. */
function wireSearchToggle() {
  const btn = $('chat-search-btn');
  const field = $('chat-search');
  if (!btn || !field) return;

  const set = (open) => {
    field.hidden = !open;
    btn.setAttribute('aria-expanded', String(open));
    if (open) { field.focus(); return; }
    if (field.value) { field.value = ''; runSearch(''); }
  };
  set(false);

  btn.addEventListener('click', () => set(field.hidden));
  field.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { set(false); btn.focus(); }
  });
}

/* Both walls fold away so the conversation can have the window.
 *
 * Two modes, one pair of controls. On a wide window the grid track collapses
 * to zero and the middle column genuinely gets the room — that is the point,
 * and an overlay would cover the conversation rather than widen it. On a
 * narrow one the wall becomes an overlay with a scrim, because at 375px there
 * is no room to give.
 *
 * The breakpoints match the responsive block in app.css. Previously each panel
 * was display:none above its breakpoint with a text button that only appeared
 * below it, so on a desktop there was no way to reclaim the middle column and
 * on a phone the rail's routing evidence simply did not exist.
 */
const PANEL_MQ = {
  nav:  window.matchMedia('(max-width: 760px)'),
  rail: window.matchMedia('(max-width: 1180px)'),
};

function wirePanels() {
  const app = document.querySelector('.app');
  const scrim = $('scrim');
  if (!app) return;

  /* Persisted per panel, per surface: a collapsed rail on Chat should not
     collapse it on Settings, where it carries different evidence. Storage can
     throw outright (private windows, blocked site data), so reads and writes
     are guarded and the UI is correct with no stored value. */
  const surface = (location.pathname.split('/').pop() || 'index.html');
  const key = (name) => `refinix.panel.${surface}.${name}`;
  const stored = (name) => {
    try { return localStorage.getItem(key(name)); } catch (_) { return null; }
  };
  const remember = (name, value) => {
    try { localStorage.setItem(key(name), value); } catch (_) {}
  };

  const panels = {};
  for (const name of ['nav', 'rail']) {
    const el = $(name);
    const toggle = $(`${name}-toggle`);
    if (!el || !toggle) {
      /* Code and Settings carry no rail. A control for a panel that is not on
         the page is worse than no control, so it is removed rather than left
         to do nothing. */
      if (toggle) toggle.hidden = true;
      continue;
    }
    panels[name] = { el, toggle, mq: PANEL_MQ[name] };
  }

  const isOpen = (name) => app.dataset[name] === 'open';

  /* The scrim is raised by CSS — `.app[data-nav="open"] ~ .scrim`, declared
     inside the same media queries as the overlays — so there is one source of
     truth and a collapsed track on a wide window raises nothing. */
  const set = (name, open, save = true) => {
    const panel = panels[name];
    if (!panel) return;
    app.dataset[name] = open ? 'open' : 'closed';
    panel.toggle.setAttribute('aria-expanded', String(open));
    if (save) remember(name, open ? 'open' : 'closed');
  };

  for (const [name, panel] of Object.entries(panels)) {
    panel.toggle.addEventListener('click', () => set(name, !isOpen(name)));

    /* A stored choice wins on a wide window; on a narrow one both walls start
       closed regardless, because opening over the conversation is never the
       right thing to do to someone who just loaded the page. */
    set(name, panel.mq.matches ? false : stored(name) !== 'closed', false);

    /* Crossing a breakpoint changes what the same state means: leaving overlay
       mode restores the remembered choice, entering it closes. */
    panel.mq.addEventListener('change', (e) => {
      set(name, e.matches ? false : stored(name) !== 'closed', false);
    });
  }

  const closeOverlays = (refocus) => {
    for (const [name, panel] of Object.entries(panels)) {
      if (panel.mq.matches && isOpen(name)) {
        set(name, false);
        if (refocus) panel.toggle.focus();
      }
    }
  };

  if (scrim) scrim.addEventListener('click', () => closeOverlays(false));
  document.addEventListener('keydown', (e) => {
    /* Escape dismisses an overlay. It deliberately does not collapse a docked
       panel on a wide window — that is a layout preference, not a trap. */
    if (e.key === 'Escape') closeOverlays(true);
  });
}

window.addEventListener('DOMContentLoaded', () => {
  wirePanels();
  wireTheme();
  wireUpdateControl();
  syncScrollGutter();
  window.addEventListener('resize', syncScrollGutter);
  const thread = $('thread');
  if (thread) {
    thread.addEventListener('scroll', () => {
      following = atBottom();
      const jump = $('jump-latest');
      if (jump) jump.hidden = following;
    });
  }
  const jump = $('jump-latest');
  if (jump) {
    jump.addEventListener('click', () => {
      following = true;
      thread.scrollTop = thread.scrollHeight;
      jump.hidden = true;
    });
  }
  const search = $('chat-search');
  if (search) {
    search.addEventListener('input', () => {
      ++listGeneration;
      activeSearch = search.value;
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => runSearch(search.value), 220);
    });
    search.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') { search.value = ''; runSearch(''); }
    });
  }
  wireSearchToggle();
  const draftInput = $('input');
  if (draftInput) draftInput.addEventListener('input', () => {
    ++draftVersion;
    draftReady = true;
    if ($('draft-mark')) $('draft-mark').hidden = !draftInput.value;
    saveDraftSoon();
    // The context meter follows the draft, without a request per keystroke.
    refreshContextSoon();
  });
  const meter = $('context-meter');
  if (meter) {
    meter.addEventListener('click', (e) => {
      e.stopPropagation();
      if (contextPopover) closeContextPopover(true);
      else openContextPopover();
    });
  }
  document.addEventListener('click', (e) => {
    if (openMenu && !openMenu.contains(e.target)) closeMenu();
    if (plusMenu && !plusMenu.contains(e.target) && e.target !== $('plus-btn')) {
      closePlusMenu();
    }
    const pill = $('model-pill');
    if (modelPopover && !modelPopover.contains(e.target)
        && !(pill && pill.contains(e.target))) {
      closeModelPopover(false);
    }
    if (contextPopover && !contextPopover.contains(e.target)) closeContextPopover(false);
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && openMenu) closeMenu();
    if (e.key === 'Escape' && plusMenu) { closePlusMenu(); $('plus-btn').focus(); }
    if (e.key === 'Escape' && modelPopover) closeModelPopover(true);
    if (e.key === 'Escape' && contextPopover) closeContextPopover(true);
  });
  publishSlot();
  wirePairForm();
  loadStatus().catch((e) => console.error('status unavailable:', e.message));
  if ($('composer')) {
    connect();
    wireComposer();
    loadCapabilities();
    loadChats().then(() => api('/v1/chats')).then(({ chats }) => {
      if (chats.length) openChat(chats[0].chat_id);
      else { renderLife(null); loadDraft(null); loadStaged(); }
    }).catch((e) => console.error(e.message));

    $('composer').onsubmit = async (e) => {
      e.preventDefault();
      const input = $('input');
      const text = input.value.trim();
      if (!text) return;
      const skill = selectedSkill();
      if (skill && skill.state !== 'available') {
        notice(`${skill.name} is not available yet.`, 'warn',
               `${skill.detail} Remove the skill to send an ordinary request.`);
        return;
      }
      if (sending) {
        notice('A reply is still running.', 'warn',
               'Stop it first, or wait for it to finish. Your draft is kept.');
        return;
      }
      sending = true;
      $('send').disabled = true;
      try {
        await send(text, { draftText: input.value });
      } catch (err) {
        notice(err.response ? 'Request refused.' : 'Send status unknown. Check saved messages before retrying.', 'error', err.message);
      } finally {
        sending = false;
        refreshSend();
        input.focus();
      }
    };
    $('input').addEventListener('keydown', (e) => {
      // isComposing guards IME: Enter while composing selects a candidate.
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing && e.keyCode !== 229) {
        e.preventDefault();
        $('composer').requestSubmit();
      }
    });
    wireAutogrow($('input'));
    $('new-chat').onclick = newChat;
    $('cancel-btn').onclick = async () => {
      if (!activeJob || stopping) return;
      stopping = true;
      setActive(jobState);                 // shows "Stopping…" straight away
      try {
        await api('/v1/cancel', {
          method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ job_id: activeJob }),
        });
      } catch (err) {
        stopping = false;
        setActive(jobState);
        notice('That reply could not be stopped.', 'error', err.message);
      }
    };
    setInterval(() => loadStatus().catch(() => {}), 10000);
    // SSE is a notification channel; SQLite supplies any missed events.
    setInterval(() => {
      if (['running', 'queued', 'routing', 'context_preparing', 'created', 'validating']
          .includes(jobState)) replayEvents();
    }, 2000);
  } else if ($('code-composer')) {
    wireCode();
    setInterval(() => loadStatus().catch(() => {}), 15000);
  } else if ($('refresh')) {
    $('refresh').onclick = () => loadStatus().catch(() => {});
    initHubBrowse();
    setInterval(() => loadStatus().catch(() => {}), 10000);
  }
});

/* ---- Execution 4B: Explorer, file viewer and Code conversations --------- */

/* Which folders are open, per project, so a redraw does not fold the tree the
 * person just expanded. Keyed by project because two projects can hold the
 * same relative path and must not share expansion state. */
const expandedFolders = new Map();
let openFile = null;          // { repo_id, path, lines, ... }
let viewerToken = 0;          // only the newest open may paint

function foldersFor(repoId) {
  if (!expandedFolders.has(repoId)) expandedFolders.set(repoId, new Set());
  return expandedFolders.get(repoId);
}

/* The tree the coordinator returns is relative paths only. Building it here
 * from `repoFiles` keeps the Explorer and the selection list showing one set
 * of files: they cannot disagree because there is only one source. */
function buildTree(files) {
  const root = { folders: new Map(), files: [] };
  for (const entry of files || []) {
    const path = String(entry.path || '').replace(/^\/+|\/+$/g, '');
    if (!path) continue;
    const parts = path.split('/');
    let node = root;
    for (const folder of parts.slice(0, -1)) {
      if (!node.folders.has(folder)) {
        node.folders.set(folder, { folders: new Map(), files: [] });
      }
      node = node.folders.get(folder);
    }
    node.files.push({ ...entry, name: parts[parts.length - 1], path });
  }
  const convert = (node, prefix) => {
    const out = [];
    for (const name of [...node.folders.keys()].sort()) {
      const child = `${prefix}${name}`;
      out.push({ kind: 'folder', name, path: child,
                 children: convert(node.folders.get(name), `${child}/`) });
    }
    for (const file of node.files.sort((a, b) => a.name.localeCompare(b.name))) {
      out.push({ kind: 'file', name: file.name, path: file.path,
                 byte_size: file.byte_size });
    }
    return out;
  };
  return convert(root, '');
}

function treeRow({ kind, name, meta, depth, selected, expanded, onClick }) {
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'tree-row';
  button.dataset.kind = kind;
  button.style.paddingLeft = `${8 + depth * 12}px`;
  button.setAttribute('role', 'treeitem');
  if (expanded !== undefined) button.setAttribute('aria-expanded', String(expanded));
  button.setAttribute('aria-selected', String(!!selected));
  const twisty = document.createElement('span');
  twisty.className = 'tree-twisty';
  twisty.setAttribute('aria-hidden', 'true');
  twisty.textContent = expanded === undefined ? '' : '›';
  const label = document.createElement('span');
  label.className = 'tree-name';
  label.textContent = name;
  const tail = document.createElement('span');
  tail.className = 'tree-meta';
  tail.textContent = meta || '';
  button.append(twisty, label, tail);
  button.onclick = onClick;
  return button;
}

function renderExplorer() {
  const host = $('explorer');
  if (!host || !codeState) return;
  host.replaceChildren();
  if (!codeState.repositories.length) {
    const empty = document.createElement('p');
    empty.className = 'tree-note';
    empty.textContent = 'No project is connected yet. Use + to choose a folder.';
    host.append(empty);
    return;
  }
  for (const entry of codeState.repositories) {
    const isActive = entry.repo_id === codeState.active;
    const open = foldersFor(entry.repo_id);
    host.append(treeRow({
      kind: 'project', name: entry.name, meta: entry.mode || '',
      depth: 0, selected: isActive, expanded: isActive,
      onClick: () => {
        if (isActive) return;
        activateRepository(entry.repo_id);
      },
    }));
    if (!isActive) continue;
    const children = document.createElement('div');
    children.className = 'tree-children';
    children.setAttribute('role', 'group');
    if (!repoFiles.length) {
      const note = document.createElement('p');
      note.className = 'tree-note';
      note.textContent = codeState.pending_approvals?.length
        ? 'This project needs your approval before its files can be listed.'
        : 'No readable text files were found in this project.';
      children.append(note);
    } else {
      paintNodes(buildTree(repoFiles), children, 1, entry.repo_id, open);
    }
    host.append(children);

    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'tree-row';
    remove.dataset.kind = 'action';
    remove.style.paddingLeft = '20px';
    remove.setAttribute('role', 'treeitem');
    const spacer = document.createElement('span');
    spacer.className = 'tree-twisty';
    const text = document.createElement('span');
    text.className = 'tree-name';
    text.textContent = 'Remove from Refinix';
    remove.append(spacer, text, document.createElement('span'));
    remove.onclick = () => removeProject(entry);
    host.append(remove);
  }
}

let restoreFolderFocus = null;
function paintNodes(nodes, host, depth, repoId, open) {
  for (const node of nodes) {
    if (node.kind === 'folder') {
      const expanded = open.has(node.path);
      const folder = treeRow({
        kind: 'folder', name: node.name, depth, expanded,
        onClick: event => {
          if (expanded) open.delete(node.path); else open.add(node.path);
          restoreFolderFocus = event?.detail === 0 ? { repoId, path: node.path } : null;
          renderExplorer();
          restoreFolderFocus = null;
        },
      });
      host.append(folder);
      if (restoreFolderFocus?.repoId === repoId && restoreFolderFocus.path === node.path)
        queueMicrotask(() => { if (folder.isConnected) folder.focus(); });
      if (expanded) {
        const group = document.createElement('div');
        group.className = 'tree-children';
        group.setAttribute('role', 'group');
        paintNodes(node.children, group, depth + 1, repoId, open);
        host.append(group);
      }
    } else {
      host.append(treeRow({
        kind: 'file', name: node.name, depth,
        meta: selectedPaths.has(node.path) ? 'in request' : '',
        selected: openFile && openFile.repo_id === repoId
                  && openFile.path === node.path,
        onClick: () => openFileInViewer(repoId, node.path),
      }));
    }
  }
}

/* ---- the open file ----------------------------------------------------- */

function viewerState(message, kind = 'note') {
  const body = $('viewer-body');
  if (!body) return;
  const p = document.createElement('p');
  p.className = 'viewer-state';
  p.dataset.kind = kind;
  p.textContent = message;
  body.replaceChildren(p);
}

function closeViewer(persist = true) {
  const closingRepo = openFile?.repo_id || activeRepo;
  openFile = null;
  viewerToken += 1;
  const tabs = $('viewer-tabs');
  const crumb = $('viewer-crumb');
  if (tabs) tabs.hidden = true;
  if (crumb) crumb.hidden = true;
  const body = $('viewer-body');
  if (body) {
    const empty = document.createElement('p');
    empty.className = 'viewer-empty';
    empty.textContent = 'Choose a project in the Explorer, then open a file to '
      + 'read it here. Opening a file does not send it to the model.';
    body.replaceChildren(empty);
  }
  if (persist && closingRepo && codeConversation) {
    persistCodeContext(closingRepo, null).catch((err) =>
      notice('The closed file could not be remembered.', 'warn', err.message));
  }
  renderExplorer();
}

async function openFileInViewer(repoId, path, approvalId) {
  const token = ++viewerToken;
  openFile = null;
  const generation = codeGeneration;
  const tabs = $('viewer-tabs');
  const crumb = $('viewer-crumb');
  if (tabs) tabs.hidden = false;
  if ($('viewer-tab-name')) $('viewer-tab-name').textContent = path.split('/').pop();
  if (crumb) { crumb.hidden = false; crumb.textContent = path; }
  viewerState('Opening…');
  let file;
  try {
    file = await api(`/v1/code/view?repo_id=${encodeURIComponent(repoId)}`
                     + `&path=${encodeURIComponent(path)}`
                     + `&conversation_id=${encodeURIComponent(codeConversation)}`
                     + (approvalId ? `&approval_id=${encodeURIComponent(approvalId)}` : ''));
  } catch (err) {
    // A response for a file the person has already navigated away from must
    // never paint, and neither must one from a project they have left.
    if (token !== viewerToken || generation !== codeGeneration) return;
    viewerState(err.message || 'That file could not be opened.', 'error');
    return;
  }
  if (token !== viewerToken || generation !== codeGeneration) return;
  if (file.needs_approval) {
    // Remember which file this decision is about, and put the approval in
    // front of the person instead of only describing it.
    viewerState('This project asks before actions, so opening this file needs '
                + 'your approval. Opening it does not send it to the model.');
    if (codeState) {
      const known = new Set((codeState.pending_approvals || [])
        .map((a) => a.approval_id));
      if (!known.has(file.needs_approval.approval_id)) {
        codeState.pending_approvals = [...(codeState.pending_approvals || []),
                                       file.needs_approval];
      }
    }
    renderCode();
    return;
  }
  openFile = { repo_id: repoId, ...file };
  paintFile(file.lines || []);
  try {
    await persistCodeContext(repoId, file.path);
  } catch (err) {
    notice('The open file could not be remembered.', 'warn', err.message);
  }
  renderExplorer();
}

function paintFile(lines) {
  const body = $('viewer-body');
  if (!body) return;
  const grid = document.createElement('div');
  grid.className = 'code-lines';
  lines.forEach((line, index) => {
    const num = document.createElement('span');
    num.className = 'code-num';
    num.textContent = String(index + 1);
    const text = document.createElement('span');
    text.className = 'code-text';
    // Inserted as text. A file is data, and nothing in it becomes markup.
    text.textContent = line;
    grid.append(num, text);
  });
  body.replaceChildren(grid);
}

/* ---- removing a project ------------------------------------------------ */

async function removeProject(entry) {
  if (proposing) {
    notice('Wait for the current request to finish before removing this project.',
           'error');
    return;
  }
  const ok = window.confirm(
    `Remove “${entry.name}” from Refinix?\n\n`
    + 'This disconnects the folder from Refinix. Your files are not deleted, '
    + 'renamed or changed in any way, and the folder stays exactly where it is.');
  if (!ok) return;
  let result;
  try {
    result = await codeApi('/v1/code/forget', {
      repo_id: entry.repo_id, discard_undo: false });
    if (result.confirmation_required) {
      const discard = window.confirm(
        `Refinix is holding ${result.undo_lost} original file copy/copies for `
        + 'changes in this project. Remove it anyway and put those Undo actions '
        + 'out of reach?');
      if (!discard) return;
      result = await codeApi('/v1/code/forget', {
        repo_id: entry.repo_id, discard_undo: true });
    }
  } catch (err) {
    // The coordinator refuses while work is in flight; that refusal is the
    // authoritative one and is shown as it arrives.
    notice('That project could not be removed.', 'error', err.message);
    return;
  }
  if (!result.disconnected) return;
  expandedFolders.delete(entry.repo_id);
  if (openFile && openFile.repo_id === entry.repo_id) closeViewer();
  await loadCodeState(null, { reset: true });
}

/* ---- Code conversations ------------------------------------------------ */

let codeConversation = null;
let codeConversations = [];
let conversationGeneration = 0;

async function loadCodeConversations() {
  try {
    const body = await api('/v1/code/conversations');
    codeConversations = body.conversations || [];
  } catch (_) {
    codeConversations = [];
  }
  renderConversationHead();
  return codeConversations;
}

function renderConversationHead() {
  const title = $('conv-title');
  if (title) {
    const current = codeConversations.find((c) => c.chat_id === codeConversation);
    title.textContent = current ? current.title : 'Code conversation';
  }
  const list = $('conv-history-list');
  if (!list || list.hidden) return;
  list.replaceChildren();
  if (!codeConversations.length) {
    const empty = document.createElement('p');
    empty.className = 'tree-note';
    empty.textContent = 'No Code conversations yet.';
    list.append(empty);
    return;
  }
  for (const entry of codeConversations) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'conv-item';
    button.setAttribute('aria-current', String(entry.chat_id === codeConversation));
    const name = document.createElement('span');
    name.className = 'conv-item-name';
    name.textContent = entry.title;
    const meta = document.createElement('span');
    meta.className = 'conv-item-meta';
    // A disconnected project stays named and stays unavailable. Reopening
    // this conversation must not reconnect a folder behind the person's back.
    meta.textContent = entry.repo_id
      ? (entry.project_available ? `Project: ${entry.repo_name}`
                                 : 'Project no longer connected')
      : 'No project recorded';
    button.append(name, meta);
    button.onclick = () => selectConversation(entry.chat_id);
    list.append(button);
  }
}

async function selectConversation(chatId) {
  const selection = ++conversationGeneration;
  codeConversation = chatId;
  // A newer selection wins, so a slow load for the conversation just left
  // cannot paint its proposal into the one now on screen.
  if (typeof clearCodeResults === 'function') clearCodeResults();
  closeViewer(false);
  const list = $('conv-history-list');
  if (list) { list.hidden = true; }
  const toggle = $('conv-history');
  if (toggle) toggle.setAttribute('aria-expanded', 'false');
  renderConversationHead();

  const entry = codeConversations.find((c) => c.chat_id === chatId);
  // A project that was removed stays removed. Reopening history must not
  // reconnect a folder behind the person's back.
  const project = entry && entry.project_available ? entry.repo_id : null;
  await loadCodeState(project, { reset: true });
  if (conversationGeneration !== selection || codeConversation !== chatId) return;
  const generation = codeGeneration;
  await restoreConversationTurns(chatId, generation);
  if (conversationGeneration !== selection || codeConversation !== chatId) return;
  const remembered = codeState?.conversation?.open_path;
  if (project && remembered) {
    await openFileInViewer(project, remembered);
  }
}

/* The persisted turns of one Code conversation, so reopening it shows the
 * work rather than an empty panel. */
async function restoreConversationTurns(chatId, generation) {
  let body;
  try {
    body = await api(`/v1/messages?chat_id=${encodeURIComponent(chatId)}`);
  } catch (err) {
    notice('That conversation could not be reopened.', 'error', err.message);
    return;
  }
  if (codeGeneration !== generation || codeConversation !== chatId) return;
  for (const message of body.messages || []) {
    showCodeResult((article) => {
      const p = document.createElement('p');
      p.className = message.role === 'user' ? 'card-lead' : 'prose-note';
      p.textContent = message.text;
      article.append(p);
    }, `restored-${message.message_id}`);
  }
}

async function newCodeConversation() {
  let made;
  try {
    made = await codeApi('/v1/code/conversation', {
      title: '', repo_id: codeState?.active || null });
    codeConversation = made.chat_id;
  } catch (err) {
    notice('A new conversation could not be started.', 'error', err.message);
    return;
  }
  ++conversationGeneration;
  // A new conversation clears the visible work, and forgets no project.
  if (typeof clearCodeResults === 'function') clearCodeResults();
  closeViewer(false);
  await loadCodeConversations();
  await loadCodeState(made.repo_id || null, { reset: true });
}

async function initializeCode() {
  await loadCodeConversations();
  if (codeConversations.length) {
    await selectConversation(codeConversations[0].chat_id);
  } else {
    await newCodeConversation();
  }
}

function wireConversationControls() {
  const fresh = $('conv-new');
  if (fresh) fresh.onclick = () => newCodeConversation();
  const history = $('conv-history');
  const list = $('conv-history-list');
  if (history && list) {
    history.onclick = () => {
      const open = list.hidden;
      list.hidden = !open;
      history.setAttribute('aria-expanded', String(open));
      if (open) renderConversationHead();
    };
  }
  const close = $('viewer-close');
  if (close) close.onclick = () => closeViewer();
  const connect = $('connect-btn-nav');
  if (connect && $('connect-btn')) {
    connect.onclick = () => $('connect-btn').click();
  }
}

/* ---- Execution 4C: where the work runs --------------------------------- */

/* Chosen by the person, sent with the request, and recorded on the proposal.
 * `this_device` never contacts the worker; `distributed` keeps the Kubernetes
 * sandbox requirement exactly as it was. */
let executionTarget = 'this_device';

/* Named by role. A paired worker is whatever computer the person connected,
 * and calling it "Ubuntu" told every other pairing something untrue. */
const TARGETS = [
  { id: 'this_device', name: 'This device',
    tag: 'local model, no sandbox tests' },
  { id: 'distributed', name: 'Paired worker',
    tag: 'sandbox tested' },
];

function appendTargetChoices(box) {
  /* "Paired worker" is a post-Beta target: offered only when the coordinator
   * reports the paired-computer feature on. */
  const meshOn = !!(lastStatus && lastStatus.features && lastStatus.features.mesh);
  if (!meshOn) {
    executionTarget = 'this_device';
    return;
  }
  appendChoiceGroup(box, 'Run on', TARGETS, executionTarget, (id) => {
    executionTarget = id;
  });
  const note = document.createElement('p');
  note.className = 'mp-note';
  note.textContent = executionTarget === 'this_device'
    ? 'Runs on the local model. Changes are reviewed here and written after '
      + 'Refinix’s own checks — the sandbox tests do not run, and '
      + 'Refinix keeps a copy of every file it replaces so you can undo it.'
    : 'Generates on the paired worker and requires a passing sandbox '
      + 'validation before any file is written.';
  box.append(note);
}
