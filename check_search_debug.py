import os
from bs4 import BeautifulSoup

def main():
    html_path = "E:\\Avinash\\ai_job_tracker_setup\\search_debug.html"
    if not os.path.exists(html_path):
        print("search_debug.html not found!")
        return

    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")
    print("Parsed successfully. HTML length:", len(html))

    # Let's see if there are any srp-jobtuple-wrapper divs
    found = soup.select("div.srp-jobtuple-wrapper")
    print(f"srp-jobtuple-wrapper count: {len(found)}")

    found_tuple = soup.select("div.jobTuple")
    print(f"jobTuple count: {len(found_tuple)}")

    # Print first 20 a tags with class "title" or hrefs
    titles = soup.find_all("a", class_="title")
    print(f"a.title count: {len(titles)}")
    for t in titles[:5]:
        print(f"  Title: {t.get_text(strip=True)} | Href: {t.get('href')}")

    # Print body text snippet
    body_text = soup.get_text(separator=" ", strip=True)[:1000]
    print("\nBody text snippet:")
    print(body_text)

if __name__ == "__main__":
    main()
