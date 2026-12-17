let slowMode = false;
let lastTraceCmd = '';

const $ = (id) => document.getElementById(id);
const getKey = () => $('apiKey').value.trim();
const getReqId = () => $('reqId').value.trim();
const getMatchId = () => $('matchId').value.trim() || '1';

function buildHeaders(useKey) {
    const headers = {};
    if (useKey && getKey()) headers['X-API-Key'] = getKey();
    if (getReqId()) headers['X-Request-ID'] = getReqId();
    return headers;
}

function renderResult(url, status, ms, reqId, cache, bodyText) {
    const errCls = status >= 400 ? ' err' : '';
    const cachePart = cache ? `<span>Cache: <span class="badge">${cache}</span></span>` : '';

    $('meta').innerHTML = `
    <span>URL: <b>${url}</b></span>
    <span>HTTP: <span class="badge${errCls}">${status}</span></span>
    <span>Время: <b>${ms} мс</b></span>
    <span>X-Request-ID: <span class="badge">${reqId || '-'}</span></span>
    ${cachePart}
  `;

    try {
        $('out').textContent = JSON.stringify(JSON.parse(bodyText), null, 2);
    } catch {
        $('out').textContent = bodyText;
    }

    if (reqId) {
        lastTraceCmd = `docker compose logs | grep "${reqId}"`;
        $('traceCmd').textContent = lastTraceCmd;
        $('traceBar').hidden = false;
    }
}

function copyTrace() {
    if (!lastTraceCmd) return;
    navigator.clipboard.writeText(lastTraceCmd);
    const btn = $('copyBtn');
    btn.textContent = 'Скопировано';
    setTimeout(() => { btn.textContent = 'Копировать'; }, 1200);
}

async function callApi(url, useKey) {
    const t0 = performance.now();
    const res = await fetch(url, { headers: buildHeaders(useKey) });
    const text = await res.text();
    const ms = Math.round(performance.now() - t0);
    renderResult(url, res.status, ms, res.headers.get('X-Request-ID'), res.headers.get('X-Cache-Status'), text);
}

async function demoBalance() {
    const url = '/api/matches/' + getMatchId();
    const lines = [];
    $('meta').innerHTML = `Выполняем 6 запросов к <b>${url}</b>...`;

    for (let i = 1; i <= 6; i++) {
        const t0 = performance.now();
        const res = await fetch(url, { headers: buildHeaders(true) });
        const ms = Math.round(performance.now() - t0);
        const data = await res.json();
        lines.push(`Запрос #${i}: HTTP ${res.status} (${ms} мс) -> ${data.served_by || data.error}`);
        $('out').textContent = lines.join('\n');
        if (i < 6) await new Promise((r) => setTimeout(r, 550));
    }

    $('meta').innerHTML = `Балансировка завершена: <b>${url}</b>`;
}

async function demoRateLimit() {
    const url = '/api/matches';
    const tasks = Array.from({ length: 8 }, (_, idx) =>
        fetch(url, { headers: buildHeaders(true) }).then(async (r) => ({
            n: idx + 1,
            status: r.status,
            reqId: r.headers.get('X-Request-ID'),
        }))
    );
    const results = await Promise.all(tasks);
    const okCount = results.filter((r) => r.status === 200).length;
    const limCount = results.filter((r) => r.status === 429).length;

    $('meta').innerHTML = `
    <span>Залп из 8 запросов:</span>
    <span class="badge">200 OK: ${okCount}</span>
    <span class="badge err">429 Limited: ${limCount}</span>
  `;
    $('out').textContent = results
        .map((r) => `Запрос #${r.n}: HTTP ${r.status} | req_id=${r.reqId}`)
        .join('\n');
}

function updateSlowBtn(isSlow) {
    slowMode = isSlow;
    const btn = $('slowBtn');
    btn.classList.toggle('is-on', isSlow);
    btn.textContent = isSlow ? 'Задержка stats: ВКЛ (3с)' : 'Задержка stats: ВЫКЛ';
}

async function toggleSlow() {
    const res = await fetch('/api/stats/mode', {
        method: 'POST',
        headers: { ...buildHeaders(true), 'Content-Type': 'application/json' },
        body: JSON.stringify({ slow: !slowMode }),
    });
    const text = await res.text();
    if (res.ok) {
        const data = JSON.parse(text);
        updateSlowBtn(Boolean(data.slow));
    }
    renderResult('/api/stats/mode', res.status, 0, res.headers.get('X-Request-ID'), null, text);
}

(async function syncSlow() {
    try {
        const res = await fetch('/api/stats/mode', { headers: buildHeaders(true) });
        if (res.ok) {
            const data = await res.json();
            updateSlowBtn(Boolean(data.slow));
        }
    } catch { }
})();