import time
import json
import os
import schedule
import subprocess
from datetime import datetime

# Твої існуючі модулі
from modules.wazuh_collector import get_latest_alerts
from modules.ai_engine import ask_llama
from modules.gvm_scanner import get_system_vulnerabilities
from modules.network_scanner import scan_network
from modules.tg_bot import send_tg_alert
from modules.ansible_manager import run_remediation

# НОВИЙ МОДУЛЬ (Jira)
try:
    from modules.jira_manager import create_jira_issue
except ImportError:
    print("⚠️ Модуль jira_manager не знайдено. Jira буде пропущена.")
    def create_jira_issue(s, d): return None

def run_nuclei(target="127.0.0.1"):
    """Запуск сканера Nuclei для перевірки вразливостей прикладного рівня"""
    print(f"🧬 [STEP 2.5] Running Nuclei Vulnerability Scan on {target}...")
    try:
        # -silent прибирає банер, -severity фільтрує дрібниці
        cmd = ["nuclei", "-u", target, "-silent", "-severity", "medium,high,critical"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.stdout if result.stdout else "Nuclei: No critical issues found."
    except Exception as e:
        return f"Nuclei Error: {e}"

def main():
    print("\n" + "="*60)
    print("🛡️  MAGISTER SOAR SYSTEM: FULL AUTOMATION CYCLE")
    print(f"📅 Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    # [STEP 1] Мережевий аналіз (Nmap)
    print("\n[STEP 1] Running Hybrid Network Analysis...")
    network_context = scan_network()

    # [STEP 2] OpenVAS
    print("[STEP 2] Fetching Local Vulnerabilities (OpenVAS)...")
    vulns_context = get_system_vulnerabilities()
    
    # [STEP 2.5] Nuclei
    nuclei_context = run_nuclei("127.0.0.1")

    # [STEP 3] Wazuh SIEM - ОТРИМАННЯ АЛЕРТІВ (Це було пропущено)
    print("[STEP 3] Processing Wazuh SIEM alerts...")
    alerts = get_latest_alerts(limit=1)

    if not alerts:
        print("✅ No active threats detected in SIEM.")
        # Навіть якщо немає алерту, оновимо дашборд пустим звітом
        return

    # ОСНОВНИЙ ЦИКЛ ОБРОБКИ АЛЕРТІВ (Тепер відступи правильні)
    for alert in alerts:
        desc = alert.get('desc', 'Unknown Security Event')
        lvl = int(alert.get('level', 0))
        
        # Динамічний план ремедіації
        if "PostgreSQL" in desc or "sql" in desc.lower():
            ansible_plan = "Hardening Database configuration & patching SQL-related CVEs"
        elif "ssh" in desc.lower() or "brute" in desc.lower():
            ansible_plan = "Blocking malicious IP via IPtables & updating SSH keys"
        else:
            ansible_plan = f"Standard Security Patching for: {desc[:30]}..."

        # Формування промпту для ШІ
        prompt = (
            f"SYSTEM: Senior SOC Analyst Mode.\n"
            f"DATA:\n- Alert: {desc}\n- Network: {network_context}\n"
            f"- OpenVAS: {vulns_context}\n- Nuclei: {nuclei_context}\n\n"
            f"TASK: Analyze correlation. Provide Risk Score and Summary. English only."
        )

        print("🧠 AI is correlating hybrid sources (DeepSeek-R1 via Ollama)...")
        analysis = ask_llama(prompt)
        
        jira_key = None
        # [STEP 4] Jira Case Management
        if lvl >= 2:
            print(f"🎫 Creating Jira Ticket for Level {lvl} alert...")
            jira_description = (
                f"h3. AI Analysis\n{analysis}\n\n"
                f"h3. Nuclei Context\n{nuclei_context}\n\n"
                f"h3. Recommended Plan\n{ansible_plan}"
            )
            jira_key = create_jira_issue(desc, jira_description)
            if jira_key:
                send_tg_alert(f"🎫 *JIRA TICKET CREATED*: [{jira_key}](https://magister-soar.atlassian.net/browse/{jira_key})", "1", "Case Management")

        # [STEP 5] Надсилаємо звіт в Telegram
        print("📤 Sending report with Interactive Buttons to Telegram...")
        send_tg_alert(analysis, lvl, desc, ansible_plan=ansible_plan)

        # [STEP 6] Інтерактивне реагування (HITL)
        approved = False
        patch_result = "Monitored / No Action"

        if lvl >= 2:
            print(f"⏳ Очікування підтвердження (Level {lvl} >= 2)...")
            
            # Очищаємо старий прапорець перед очікуванням
            if os.path.exists("patch_approved.txt"):
                os.remove("patch_approved.txt")

            # Цикл очікування (4 хвилини)
            for _ in range(240): 
                if os.path.exists("patch_approved.txt"):
                    approved = True
                    break
                time.sleep(1)

            if approved:
                print(f"🚀 ПІДТВЕРДЖЕНО! Запуск Ansible для: {ansible_plan}")
                patch_result = run_remediation()
                send_tg_alert(f"✅ *ANSIBLE SUCCESS* \n{patch_result}", "5", "Result")
                if os.path.exists("patch_approved.txt"):
                    os.remove("patch_approved.txt")
            else:
                print("⏭️ Підтвердження не отримано. Тайм-аут.")
                patch_result = "Timeout / Rejected"
            
            send_tg_alert(f"🏁 *SOAR CYCLE COMPLETE* \nStatus: {patch_result}", "1", "Process Status")

        # Збереження для дашборду
        with open('last_report.json', 'w') as f:
            json.dump({
                "desc": desc, 
                "level": lvl, 
                "analysis": analysis, 
                "time": datetime.now().strftime('%H:%M:%S'),
                "status": "Patched" if approved else "Monitored",
                "jira": jira_key
            }, f)

    print("\n" + "="*60)
    print(f"🏁 CYCLE FINISHED AT {datetime.now().strftime('%H:%M:%S')}")
    print("⏳ Waiting for next scheduled run (2 min)...")

# --- БЛОК ЗАПУСКУ ---
if __name__ == "__main__":
    # Перший запуск
    main()
    
    # Налаштування планувальника
    schedule.every(2).minutes.do(main)

    print("\n🚀 SOAR Scheduler started. План: кожні 2 хвилини.")
    print("Натисніть Ctrl+C для зупинки.")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Роботу системи зупинено користувачем.")