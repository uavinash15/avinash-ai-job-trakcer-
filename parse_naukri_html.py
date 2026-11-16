import os
from bs4 import BeautifulSoup

def main():
    html_path = "E:\\Avinash\\ai_job_tracker_setup\\naukri_debug.html"
    if not os.path.exists(html_path):
        print("naukri_debug.html not found!")
        return

    print("Loading naukri_debug.html...")
    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")
    print("Parsed successfully. HTML length:", len(html))

    # Let's search for some patterns
    # Find all divs and list their unique classes that contain "tuple", "job", "card", "srp"
    print("\n--- Searching for divs/articles with class containing keywords ---")
    divs = soup.find_all(["div", "article", "li"])
    class_counts = {}
    for d in divs:
        classes = d.get("class", [])
        for c in classes:
            class_counts[c] = class_counts.get(c, 0) + 1

    interesting_classes = sorted(
        [c for c in class_counts if any(kw in c.lower() for kw in ["job", "tuple", "card", "srp", "result", "row"])],
        key=lambda x: class_counts[x],
        reverse=True
    )
    print("Interesting classes found:")
    for c in interesting_classes[:30]:
        print(f"  Class: {c} - Count: {class_counts[c]}")

    # Find elements that have data-job-id or custom attributes
    print("\n--- Attributes starting with data- ---")
    data_attrs = set()
    for el in soup.find_all(True):
        for attr in el.attrs:
            if attr.startswith("data-"):
                data_attrs.add(attr)
    print("Data attributes found:", data_attrs)

    # Let's search for anchor tags with class containing 'title'
    print("\n--- Anchor tags containing href with job details ---")
    anchors = soup.find_all("a", href=True)
    job_anchors = []
    for a in anchors:
        href = a["href"]
        text = a.get_text(strip=True)
        if "naukri.com/job-listings" in href or "-jobs" in href:
            job_anchors.append((text, href, a.get("class", [])))

    print(f"Found {len(job_anchors)} job-like links:")
    for text, href, cls in job_anchors[:15]:
        print(f"  Text: {repr(text)}")
        print(f"  Href: {href[:100]}")
        print(f"  Class: {cls}")
        print("  --")

    # Let's trace back from one job-like link to its ancestors
    if job_anchors:
        print("\n--- Ancestor chain for first job link ---")
        first_a = None
        for a in soup.find_all("a", href=True):
            if "naukri.com/job-listings" in a["href"]:
                first_a = a
                break
        
        if first_a:
            curr = first_a
            depth = 0
            while curr and depth < 10:
                parent = curr.parent
                if not parent:
                    break
                cls_str = ".".join(parent.get("class", [])) if parent.get("class") else ""
                print(f"  Parent depth {depth}: <{parent.name} class='{cls_str}' id='{parent.get('id', '')}'>")
                # print snippet of html
                print(f"    Snippet: {str(parent)[:200]}")
                curr = parent
                depth += 1

if __name__ == "__main__":
    main()
