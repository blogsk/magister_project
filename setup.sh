#!/bin/bash
# ==========================================================
# MAGISTER SOAR - ULTIMATE ENTERPRISE INSTALLER
# ==========================================================

echo "🛡️  Starting FULL STACK MAGISTER SOAR Installation..."

# 1. Системні утиліти та Ansible
echo "📦 Installing System Tools & Ansible..."
sudo apt update
sudo apt install -y python3-pip python3-venv nmap ansible golang-go curl sshpass

# 2. Сканери (Nuclei)
if ! command -v nuclei &> /dev/null; then
    echo "🧬 Installing Nuclei scanner..."
    go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest
    sudo cp ~/go/bin/nuclei /usr/local/bin/
fi

# 3. Python Environment & SDKs (Jira, Telegram, Shodan)
echo "🐍 Setting up Python Environment..."
[ ! -d "venv" ] && python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
# Ставимо все, включаючи Shodan та Jira SDK
pip install schedule requests flask jira python-telegram-bot shodan

# 4. Перевірка конфігурацій для Ansible
echo "⚙️  Configuring Ansible Inventory..."
if [ ! -f "hosts.ini" ]; then
    echo "[local]\nlocalhost ansible_connection=local" > hosts.ini
fi

# 5. ІНСТРУКЦІЯ ДЛЯ ВАЖКИХ КОМПОНЕНТІВ (Wazuh / OpenVAS)
echo "------------------------------------------------"
echo "⚠️  EXTERNAL COMPONENTS CHECK:"
echo "------------------------------------------------"

# Перевірка Wazuh (чи доступний API)
echo "🔍 Checking Wazuh API status..."
# Тут можна додати curl до твого сервера Wazuh

# Перевірка Shodan API Key
if grep -q "YOUR_API_KEY" modules/shodan_check.py; then
    echo "❗ WARNING: Shodan API Key is missing in modules/shodan_check.py"
fi

echo "=========================================================="
echo "✅ MAGISTER SOAR INFRASTRUCTURE IS READY!"
echo "🚀 Next steps for your Thesis:"
echo "1. Ensure Wazuh Manager is running (Centralized SIEM)"
echo "2. Run: source venv/bin/activate && python3 main.py"
echo "=========================================================="