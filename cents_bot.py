import os
import time
import requests
from bs4 import BeautifulSoup

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
URL = "https://testcisia.it/calendario.php?tolc=cents&l=gb&lingua=inglese"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}


def send_telegram_alert(message: str):
    api_url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
    }
    for _ in range(3):  # Sends 3 quick alerts per open slot
        requests.post(api_url, data=payload, timeout=10)
        time.sleep(2)


def check_availability():
    response = requests.get(URL, headers=HEADERS, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    rows = soup.find_all("tr")

    for row in rows:
        cols = [td.get_text(strip=True) for td in row.find_all("td")]
        if len(cols) < 8:
            continue

        test_format, university, region, city, deadline, seats, state, test_date = cols[:8]

        if "CENT@HOME" not in test_format.upper():
            continue

        state_upper = state.upper()
        is_available = (
            "AVAILABLE" in state_upper
            and "NOT LONGER AVAILABLE" not in state_upper
            and "CLOSED" not in state_upper
        )

        if is_available:
            msg = (
                f"🚨 *CEnT@HOME Slot Available!*\n\n"
                f"*University:* {university}\n"
                f"*Date:* {test_date}\n"
                f"*Seats:* {seats}\n"
                f"*Deadline:* {deadline}\n"
                f"*Status:* {state}\n\n"
                f"⚡ Log in immediately to book before seats fill up.\n\n"
                f"[Open CISIA Calendar]({URL})"
            )
            send_telegram_alert(msg)


if __name__ == "__main__":
    check_availability()
