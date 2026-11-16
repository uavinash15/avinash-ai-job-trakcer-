import os
from bs4 import BeautifulSoup

def main():
    html_path = "E:\\Avinash\\ai_job_tracker_setup\\naukri_debug.html"
    if not os.path.exists(html_path):
        return

    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")
    cards = soup.find_all("div", class_="srp-jobtuple-wrapper")
    
    # Let's look at Card 1's tag section
    card1 = cards[1]
    # Find all elements inside Card 1 that might contain "software engineer" as a tag
    for tag in card1.find_all(True):
        if tag.get_text(strip=True) == "software engineer":
            parent = tag.parent
            print(f"Parent tag: <{parent.name} class={parent.get('class')}>")
            print(f"Parent HTML: {str(parent)[:300]}")
            grandparent = parent.parent
            print(f"Grandparent tag: <{grandparent.name} class={grandparent.get('class')}>")
            print(f"Grandparent HTML: {str(grandparent)[:400]}")
            break

if __name__ == "__main__":
    main()
