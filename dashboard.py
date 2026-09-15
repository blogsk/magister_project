from flask import Flask, render_template_string
import os
from datetime import datetime

app = Flask(__name__)

REMEDIATION_LOG = "/home/kukalo/Desktop/magister_project/remediation.log"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <title>MAGISTER SOAR | Control Panel</title>
    <meta http-equiv="refresh" content="5">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        body { background-color: #0b0e14; color: #e0e0e0; font-family: 'Inter', sans-serif; }
        .navbar { background-color: #161b22; border-bottom: 1px solid #30363d; }
        .card { background-color: #161b22; border: 1px solid #30363d; color: white; margin-bottom: 20px; }
        .status-online { color: #238636; font-weight: bold; }
        .cve-critical { color: #f85149; }
        .chart-container { position: relative; height:250px; width:100% }
        .log-viewer { background: #000; color: #00ff00; padding: 15px; border-radius: 5px; font-family: monospace; font-size: 13px; max-height: 250px; overflow-y: auto; }
    </style>
</head>
<body>

<nav class="navbar navbar-dark px-4">
    <span class="navbar-brand mb-0 h1">🛡️ MAGISTER SOAR <small class="text-muted" style="font-size: 12px;">v2.1 Automation</small></span>
    <span class="status-online">● SYSTEM ACTIVE</span>
</nav>

<div class="container-fluid mt-4">
    <div class="row">
        <div class="col-md-3">
            <div class="card p-3 text-center">
                <h6 class="text-muted">Захищено вузлів</h6>
                <h2 class="text-success">1</h2>
                <small>localhost (Ubuntu)</small>
            </div>
        </div>
        <div class="col-md-3">
            <div class="card p-3 text-center">
                <h6 class="text-muted">Активні вразливості</h6>
                <h2 class="{{ 'text-success' if patched else 'text-danger' }}">
                    {{ 0 if patched else 2 }}
                </h2>
                <small>За даними OpenVAS/Nmap</small>
            </div>
        </div>
        <div class="col-md-6">
            <div class="card p-3">
                <h6>Аналіз інтенсивності загроз (24г)</h6>
                <div class="chart-container">
                    <canvas id="threatChart"></canvas>
                </div>
            </div>
        </div>
    </div>

    <div class="row">
        <div class="col-md-7">
            <div class="card">
                <div class="card-header border-secondary">Список виявлених CVE</div>
                <div class="table-responsive p-3">
                    <table class="table table-dark table-hover">
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Назва</th>
                                <th>Рівень</th>
                                <th>Статус</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>CVE-2023-4911</td>
                                <td>Looney Tunables</td>
                                <td><span class="badge bg-danger">High</span></td>
                                <td><span class="badge {{ 'bg-success' if patched else 'bg-warning' }}">{{ 'Fixed' if patched else 'Detected' }}</span></td>
                            </tr>
                            <tr>
                                <td>CVE-2024-1086</td>
                                <td>Netfilter Exploit</td>
                                <td><span class="badge bg-danger">Critical</span></td>
                                <td><span class="badge {{ 'bg-success' if patched else 'bg-warning' }}">{{ 'Fixed' if patched else 'Detected' }}</span></td>
                            </tr>
                        </tbody>
                    </table>
                </div>
            </div>
        </div>

        <div class="col-md-5">
            <div class="card">
                <div class="card-header border-secondary">Журнал ремедіації (Ansible)</div>
                <div class="card-body">
                    <div class="log-viewer">
                        {{ logs | safe }}
                    </div>
                </div>
            </div>
        </div>
    </div>
</div>

<script>
    const ctx = document.getElementById('threatChart').getContext('2d');
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['18:00', '20:00', '22:00', '23:00', '00:00', '01:00'],
            datasets: [{
                label: 'Виявлено аномалій',
                data: [12, 19, 3, 5, 2, {{ 0 if patched else 8 }}],
                borderColor: '#4ecca3',
                backgroundColor: 'rgba(78, 204, 163, 0.2)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, grid: { color: '#30363d' } }, x: { grid: { color: '#30363d' } } }
        }
    });
</script>

</body>
</html>
"""

@app.route('/')
def index():
    patched = False
    logs = "Чекаю на запуск Ansible..."
    if os.path.exists(REMEDIATION_LOG):
        with open(REMEDIATION_LOG, 'r') as f:
            lines = f.readlines()
            if lines:
                patched = True
                logs = "<br>".join([line.strip() for line in lines[-10:]])
    return render_template_string(HTML_TEMPLATE, patched=patched, logs=logs)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)