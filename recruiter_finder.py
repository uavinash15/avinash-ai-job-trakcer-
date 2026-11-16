"""
Recruiter/HR contact finder.
Uses Apollo.io Data Enrichment API to find actual hiring managers and recruiters.
Falls back to web dorking and JD parsing.
"""
import os
import re
import urllib.request
import urllib.parse
import requests
import socket
from typing import Optional, Dict
from dotenv import load_dotenv

load_dotenv()

KNOWN_DOMAINS = {
    'flipkart': 'flipkart.com', 'google': 'google.com', 'microsoft': 'microsoft.com', 
    'amazon': 'amazon.com', 'meta': 'meta.com', 'swiggy': 'swiggy.in', 
    'zomato': 'zomato.com', 'razorpay': 'razorpay.com', 'paytm': 'paytm.com', 
    'phonepe': 'phonepe.com', 'meesho': 'meesho.com', 'cred': 'cred.club', 
    'groww': 'groww.in', 'myntra': 'myntra.com', 'zepto': 'zeptonow.com', 
    'cognizant': 'cognizant.com', 'infosys': 'infosys.com', 'tcs': 'tcs.com', 
    'wipro': 'wipro.com', 'accenture': 'accenture.com', 'deloitte': 'deloitte.com'
}

EMAIL_REGEX = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')

def find_contact_in_description(description: str) -> Optional[Dict]:
    """Check if the job posting itself lists a contact email."""
    if not description:
        return None
    matches = EMAIL_REGEX.findall(description)
    valid = [m for m in matches if 'noreply' not in m.lower() and 'no-reply' not in m.lower()]
    if valid:
        return {'email': valid[0], 'name': 'Hiring Team', 'source': 'job_description', 'verified': True}
    return None

def hunt_email_apollo(company: str) -> Optional[Dict]:
    """Uses Apollo.io API to find a real recruiter at the company."""
    api_key = os.getenv("APOLLO_API_KEY")
    if not api_key or api_key == 'paste_your_key_here' or api_key == 'your_copied_key_here':
        return None
        
    url = "https://api.apollo.io/v1/mixed_people/search"
    headers = {
        "Content-Type": "application/json",
        "Cache-Control": "no-cache",
        "X-Api-Key": api_key
    }
    data = {
        "q_keywords": company,
        "person_titles": ["Recruiter", "Talent Acquisition", "HR Manager", "Technical Recruiter", "Head of Data Science"],
        "per_page": 3
    }
    
    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)
        if response.status_code == 200:
            people = response.json().get('people', [])
            for person in people:
                email = person.get('email')
                if email and 'noreply' not in email.lower():
                    name = f"{person.get('first_name', '')} {person.get('last_name', '')}".strip()
                    return {
                        'email': email,
                        'name': name if name else 'Recruiting Team',
                        'source': 'Apollo.io AI Match',
                        'verified': True
                    }
    except Exception as e:
        print(f"  [DEBUG] Apollo API Error: {e}")
        
    return None

def hunt_email_on_web(company: str) -> Optional[Dict]:
    """Fallback: Uses the Dorking strategy to search the web for the company's HR email."""
    safe_domain = "".join(c for c in company.lower() if c.isalnum())
    query = f'"{company}" AND ("talent acquisition" OR "recruiter" OR "hr") AND "email"'
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
    
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        )
        html = urllib.request.urlopen(req, timeout=5).read().decode('utf-8')
        matches = EMAIL_REGEX.findall(html)
        
        for m in matches:
            m_lower = m.lower()
            if 'noreply' in m_lower or 'example' in m_lower or 'w3.org' in m_lower or 'duckduckgo' in m_lower:
                continue
            if safe_domain in m_lower or 'gmail.com' in m_lower or 'yahoo' in m_lower:
                return {'email': m, 'name': 'Recruitment Team', 'source': 'Web Dorking Search', 'verified': False}
    except Exception:
        pass
    return None

def hunt_standard_career_emails(company: str) -> Optional[Dict]:
    """Layer 1.5: Try standard corporate email patterns."""
    if not company:
        return None
        
    comp_clean = company.lower().strip()
    
    if comp_clean in KNOWN_DOMAINS:
        domain = KNOWN_DOMAINS[comp_clean]
    else:
        domain = "".join(c for c in comp_clean if c.isalnum()) + ".com"
        
    patterns = ['careers', 'recruitment', 'hiring', 'talent', 'jobs', 'hr']
    for pattern in patterns:
        email = f"{pattern}@{domain}"
        try:
            socket.getaddrinfo(domain, 25)
            print(f"  [DEBUG] Found standard career email: {email}")
            return {
                'email': email,
                'name': 'Hiring Team',
                'source': 'Standard Career Pattern',
                'verified': False
            }
        except socket.error:
            print(f"  [DEBUG] Domain verification failed for {domain}")
            break
            
    return None

def find_recruiter_contact(job: Dict) -> Optional[Dict]:
    """
    Main entry point. 
    1. Tries Apollo API (Professional Enrichment)
    1.5. Tries standard career emails
    2. Tries Job Description
    3. Tries Web Dorking
    """
    company = job.get('company', '')
    
    # 1. Try Apollo API (The smartest way)
    if company and len(company) > 2:
        apollo_contact = hunt_email_apollo(company)
        if apollo_contact:
            return apollo_contact
            
    # 2. Try Job Description directly
    jd_contact = find_contact_in_description(job.get('description', ''))
    if jd_contact:
        return jd_contact
        
    # 3. Fallback to Web Dorking Hunt
    if company and len(company) > 2:
        web_contact = hunt_email_on_web(company)
        if web_contact:
            return web_contact
            
    # 4. Strict real-only email hunt: No blindly guessing careers@/hr@
    # Blind guessing causes bouncebacks (Mail Delivery Subsystem errors) and ruins Gmail sender reputation.
    # Only real emails extracted from Apollo, Job Description, or direct recruiter dorking are used.
    
    return None
