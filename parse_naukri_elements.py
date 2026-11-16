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
    print(f"Found {len(cards)} srp-jobtuple-wrapper cards.")

    if not cards:
        return

    card = cards[0]
    print("\n--- HTML structure of the first card (formatted a bit) ---")
    
    # Print pretty representation of card or specific interesting elements within it
    print("Outer card tag:", card.name, "Attributes:", card.attrs)
    
    # Find all nested elements to see where fields are
    title_a = card.find("a", class_="title")
    print("\nTitle element:")
    if title_a:
        print("  Tag:", title_a.name)
        print("  Text:", repr(title_a.get_text(strip=True)))
        print("  Attrs:", title_a.attrs)
    else:
        print("  Not found!")

    comp_a = card.find("a", class_="comp-name")
    print("\nCompany element (a.comp-name):")
    if comp_a:
        print("  Text:", repr(comp_a.get_text(strip=True)))
        print("  Attrs:", comp_a.attrs)
    else:
        print("  Not found!")

    # Let's search all classes/tags that might hold company, location, experience, salary, details
    print("\nLooking for other elements inside the card:")
    for tag in card.find_all(True):
        classes = tag.get("class", [])
        text = tag.get_text(strip=True)
        # Avoid printing container elements with huge text
        if len(text) > 150:
            text = text[:150] + "..."
        if classes:
            print(f"  <{tag.name} class={classes}>: {repr(text)}")
        else:
            print(f"  <{tag.name}>: {repr(text)}")

if __name__ == "__main__":
    main()
