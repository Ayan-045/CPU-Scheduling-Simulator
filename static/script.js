const colors = ['#2563eb', '#16a34a', '#d97706', '#9333ea', '#e11d48', '#0891b2', '#4f46e5'];

const defaultProcesses = [
    { pid: 'P1', arrival: 0, burst: 5, priority: 2 },
    { pid: 'P2', arrival: 1, burst: 3, priority: 1 },
    { pid: 'P3', arrival: 2, burst: 8, priority: 4 },
    { pid: 'P4', arrival: 3, burst: 6, priority: 3 }
];

window.addEventListener('DOMContentLoaded', () => {
    loadPreset();
    handleAlgorithmChange();
});

function handleAlgorithmChange() {
    const algo = document.getElementById('algorithm').value;
    const isPriority = algo === 'PRIORITY_NP' || algo === 'PRIORITY_P';
    const isRR = algo === 'RR';

    // Show/hide Quantum input
    document.getElementById('quantum-group').classList.toggle('hidden', !isRR);

    // Show/hide Priority columns and hint banner
    document.getElementById('priority-note').classList.toggle('hidden', !isPriority);
    document.querySelectorAll('.priority-col').forEach(el => {
        el.classList.toggle('hidden', !isPriority);
    });
}

function loadPreset() {
    const tbody = document.getElementById('process-tbody');
    tbody.innerHTML = '';
    defaultProcesses.forEach(p => addProcessRow(p));
    handleAlgorithmChange();
}

function addProcessRow(proc = null) {
    const tbody = document.getElementById('process-tbody');
    const nextIndex = tbody.children.length + 1;
    const data = proc || {
        pid: `P${nextIndex}`,
        arrival: 0,
        burst: 4,
        priority: 1
    };

    const algo = document.getElementById('algorithm').value;
    const isPriority = algo === 'PRIORITY_NP' || algo === 'PRIORITY_P';

    const tr = document.createElement('tr');
    tr.innerHTML = `
        <td><input type="text" class="inp-pid" value="${data.pid}"></td>
        <td><input type="number" class="inp-at" value="${data.arrival}" min="0"></td>
        <td><input type="number" class="inp-bt" value="${data.burst}" min="1"></td>
        <td class="priority-col ${isPriority ? '' : 'hidden'}">
            <input type="number" class="inp-prio" value="${data.priority}" min="0">
        </td>
        <td>
            <button type="button" class="btn-delete" onclick="removeRow(this)">Remove</button>
        </td>
    `;
    tbody.appendChild(tr);
}

function removeRow(btn) {
    const tbody = document.getElementById('process-tbody');
    if (tbody.children.length <= 1) {
        showError('At least one process is required.');
        return;
    }
    btn.closest('tr').remove();
    hideError();
}

function collectProcesses() {
    const rows = document.querySelectorAll('#process-tbody tr');
    const processes = [];

    for (const row of rows) {
        const pid = row.querySelector('.inp-pid').value.trim();
        const arrival = Number(row.querySelector('.inp-at').value);
        const burst = Number(row.querySelector('.inp-bt').value);
        const priority = Number(row.querySelector('.inp-prio').value);

        if (!pid) throw new Error('Every process must have a Process ID.');
        if (Number.isNaN(arrival) || arrival < 0) throw new Error(`Invalid Arrival Time for ${pid}.`);
        if (Number.isNaN(burst) || burst < 1) throw new Error(`Burst Time for ${pid} must be at least 1.`);
        if (Number.isNaN(priority) || priority < 0) throw new Error(`Invalid Priority for ${pid}.`);

        processes.push({ pid, arrival, burst, priority });
    }
    return processes;
}

async function runSimulation() {
    hideError();
    let processes;
    try {
        processes = collectProcesses();
    } catch (err) {
        showError(err.message);
        return;
    }

    const algorithm = document.getElementById('algorithm').value;
    const quantum = Number(document.getElementById('quantum').value) || 2;

    const response = await fetch('/api/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ algorithm, quantum, processes })
    });

    const data = await response.json();
    if (!response.ok) {
        showError(data.error || 'Simulation failed.');
        return;
    }

    renderGantt(data.gantt);
    renderMetrics(data.metrics, data.averages, algorithm);
}

function renderGantt(gantt) {
    const container = document.getElementById('gantt-chart');
    container.innerHTML = '';
    const totalTime = gantt[gantt.length - 1].end;

    gantt.forEach(block => {
        const duration = block.end - block.start;
        const widthPercent = (duration / totalTime) * 100;

        const div = document.createElement('div');
        div.className = `gantt-block ${block.pid === 'IDLE' ? 'idle' : ''}`;
        div.style.width = `${Math.max(widthPercent, 6)}%`;

        if (block.pid !== 'IDLE') {
            const num = parseInt(block.pid.replace(/\D/g, ''), 10) || 0;
            div.style.backgroundColor = colors[num % colors.length];
        }

        div.innerHTML = `
            <span>${block.pid}</span>
            <span class="gantt-time">${block.start} → ${block.end}</span>
        `;
        container.appendChild(div);
    });
}

function renderMetrics(metrics, averages, algorithm) {
    const isPriority = algorithm === 'PRIORITY_NP' || algorithm === 'PRIORITY_P';
    document.getElementById('avg-tat').textContent = averages.avg_tat;
    document.getElementById('avg-wt').textContent = averages.avg_wt;

    const tbody = document.querySelector('#metrics-table tbody');
    tbody.innerHTML = metrics.map(m => `
        <tr>
            <td><strong>${m.pid}</strong></td>
            <td>${m.arrival}</td>
            <td>${m.burst}</td>
            <td class="priority-col ${isPriority ? '' : 'hidden'}">${m.priority}</td>
            <td>${m.completion}</td>
            <td>${m.tat}</td>
            <td>${m.wt}</td>
        </tr>
    `).join('');
}

function showError(msg) {
    const banner = document.getElementById('error-banner');
    banner.textContent = msg;
    banner.classList.remove('hidden');
}

function hideError() {
    document.getElementById('error-banner').classList.add('hidden');
}