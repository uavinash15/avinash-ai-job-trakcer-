import urllib.request
import urllib.parse
import time
import re
import hashlib
from typing import List, Dict

try:
    import config
except ImportError:
    class ConfigMock:
        GOOGLE_DORK_SITES = []
        GOOGLE_DORK_KEYWORDS = []
        TARGET_COMPANIES = []
    config = ConfigMock()

def generate_job_id(url: str) -> str:
    return hashlib.md5(url.encode('utf-8')).hexdigest()

def clean_html(text: str) -> str:
    # Remove HTML tags
    clean = re.sub(r'<[^>]+>', '', text)
    # Basic entity decoding
    clean = clean.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&#x27;', "'").replace('&apos;', "'")
    return clean.strip()

def run_dorking_search() -> List[Dict]:
    results = []
    seen_urls = set()
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    # regex for duckduckgo html results
    result_pattern = re.compile(r'<a[^>]*class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.IGNORECASE)
    
    combinations_run = 0
    max_combinations = 5
    
    # 1. Search ATS platforms
    for site in config.GOOGLE_DORK_SITES:
        for keyword in config.GOOGLE_DORK_KEYWORDS:
            if combinations_run >= max_combinations:
                break
                
            query = f'site:{site} "{keyword}" Bangalore OR Bengaluru OR India'
            url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
            
            try:
                # Rotate user agents slightly or just use a standard one
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=15) as response:
                    html = response.read().decode('utf-8', errors='ignore')
                    
                matches = result_pattern.findall(html)
                for job_url, title_html in matches:
                    if job_url.startswith('//'):
                        job_url = 'https:' + job_url
                    elif job_url.startswith('/l/?uddg='):
                        try:
                            # Extract the actual URL
                            qs = urllib.parse.urlparse(job_url).query
                            parsed_url = urllib.parse.parse_qs(qs).get('uddg', [job_url])[0]
                            job_url = urllib.parse.unquote(parsed_url)
                        except:
                            pass
                            
                    if job_url not in seen_urls and site in job_url:
                        seen_urls.add(job_url)
                        title = clean_html(title_html)
                        results.append({
                            'job_id': generate_job_id(job_url),
                            'title': title,
                            'company': site,
                            'url': job_url,
                            'source': 'Google Dorking',
                            'location': 'India'
                        })
            except Exception as e:
                print(f"  [DEBUG] Error searching {site} for {keyword}: {e}")
                
            import random
            time.sleep(random.uniform(3.5, 7.5))
            combinations_run += 1
            
        if combinations_run >= max_combinations:
            break
            
    # 2. Search TARGET_COMPANIES career pages
    if combinations_run < max_combinations:
        for company in config.TARGET_COMPANIES:
            if combinations_run >= max_combinations:
                break
                
            company_domain = company.lower().replace(' ', '') + '.com'
            query = f'"{company}" careers "Data Scientist" OR "AI Engineer" OR "ML Engineer" site:{company_domain}'
            url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
            
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=15) as response:
                    html = response.read().decode('utf-8', errors='ignore')
                    
                matches = result_pattern.findall(html)
                for job_url, title_html in matches:
                    if job_url.startswith('//'):
                        job_url = 'https:' + job_url
                    elif job_url.startswith('/l/?uddg='):
                        try:
                            qs = urllib.parse.urlparse(job_url).query
                            parsed_url = urllib.parse.parse_qs(qs).get('uddg', [job_url])[0]
                            job_url = urllib.parse.unquote(parsed_url)
                        except:
                            pass
                            
                    if job_url not in seen_urls:
                        seen_urls.add(job_url)
                        title = clean_html(title_html)
                        results.append({
                            'job_id': generate_job_id(job_url),
                            'title': title,
                            'company': company,
                            'url': job_url,
                            'source': 'Google Dorking',
                            'location': 'India'
                        })
            except Exception as e:
                print(f"  [DEBUG] Error searching for {company}: {e}")
                
            import random
            time.sleep(random.uniform(3.5, 7.5))
            combinations_run += 1

    return results

if __name__ == '__main__':
    print("Starting Google Dorking search...")
    jobs = run_dorking_search()
    print(f"Found {len(jobs)} jobs.")
    for job in jobs:
        print(f"Title: {job['title']}")
        print(f"Company: {job['company']}")
        print(f"URL: {job['url']}")
        print("-" * 40)
