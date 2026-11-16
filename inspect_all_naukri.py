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
    
    print("Checking salary, experience, location tags in all 20 cards:")
    for idx, card in enumerate(cards):
        # Check exp
        exp_wrap = card.find("span", class_="exp-wrap")
        exp_wdth = card.find("span", class_="expwdth")
        exp_text = exp_wrap.get_text(strip=True) if exp_wrap else (exp_wdth.get_text(strip=True) if exp_wdth else "None")

        # Check loc
        loc_wrap = card.find("span", class_="loc-wrap")
        loc_wdth = card.find("span", class_="locWdth")
        loc_text = loc_wrap.get_text(strip=True) if loc_wrap else (loc_wdth.get_text(strip=True) if loc_wdth else "None")

        # Check salary
        sal_wrap = card.find("span", class_="sal-wrap")
        sal_wdth = card.find("span", class_="salWdth")
        sal_text = sal_wrap.get_text(strip=True) if sal_wrap else (sal_wdth.get_text(strip=True) if sal_wdth else "None")

        # Let's search inside the card for anything containing "sal" or "rupee"
        other_sal_elements = []
        for tag in card.find_all(True):
            classes = tag.get("class", [])
            for c in classes:
                if "sal" in c.lower() or "rupee" in c.lower() or "pay" in c.lower():
                    other_sal_elements.append(f"<{tag.name} class={classes}>: {tag.get_text(strip=True)}")

        print(f"Card {idx}: Exp={exp_text} | Loc={loc_text} | Sal={sal_text}")
        if other_sal_elements:
            print("  Other salary-like elements:", other_sal_elements)

        # Let's check skills/tags container
        tags_container = card.find("ul", class_="tags-li") or card.find("div", class_="tags-gt") or card.find("div", class_="tags")
        if not tags_container:
            # Let's search for list or tags
            tags_container = card.find(class_=lambda x: x and ("tag" in x.lower() or "skill" in x.lower()))
        
        # Let's see if there are any list items or spans inside the tags container
        tags_text = []
        if tags_container:
            tags_text = [t.get_text(strip=True) for t in tags_container.find_all(["li", "span"]) if t.get_text(strip=True)]
        print(f"  Tags/Skills: {tags_text[:10]}")

if __name__ == "__main__":
    main()
