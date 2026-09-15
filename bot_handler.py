import requests
import time
import os

TOKEN = "8726156743:AAFZGU_3G-bEu0MIUbIeOw2g_Q73kkIbQ7E"
URL = f"https://api.telegram.org/bot{TOKEN}/getUpdates"

def listen_for_approval():
    print("📡 Слухач кнопок Telegram запущений...")
    last_update_id = 0
    
    while True:
        try:
            response = requests.get(URL, params={"offset": last_update_id + 1, "timeout": 30})
            data = response.json()
            
            for update in data.get("result", []):
                last_update_id = update["update_id"]
                
                # Перевіряємо, чи натиснута кнопка (callback_query)
                if "callback_query" in update:
                    callback_data = update["callback_query"]["data"]
                    chat_id = update["callback_query"]["message"]["chat"]["id"]
                    
                    if callback_data == "run_patch":
                        print("✅ Отримано підтвердження від адміністратора!")
                        # Створюємо файл-прапорець
                        with open("patch_approved.txt", "w") as f:
                            f.write("approved")
                        
                        # Відправляємо фідбек у Telegram
                        requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", 
                                      json={"chat_id": chat_id, "text": "🚀 Запуск патчингу підтверджено!"})
                    
                    elif callback_data == "ignore":
                        print("❌ Адміністратор відхилив патч.")
                        if os.path.exists("patch_approved.txt"):
                            os.remove("patch_approved.txt")
                            
        except Exception as e:
            print(f"Помилка слухача: {e}")
        time.sleep(1)

if __name__ == "__main__":
    listen_for_approval()