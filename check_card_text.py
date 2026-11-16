import os
from bs4 import BeautifulSoup

def main():
    html_path = "E:\\Avinash\\ai_job_tracker_setup\\naukri_debug.html"
    if not os.path.exists(html_path):
        print("naukri_debug.html not found!")
        return

    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")
    cards = soup.find_all("div", class_="srp-jobtuple-wrapper")
    
    print("Full text of first 3 cards:")
    for idx, card in enumerate(cards[:3]):
        print(f"\n--- CARD {idx} ---")
        print(repr(card.get_text(separator=" | ", strip=True)))

if __name__ == "__main__":
    main()
