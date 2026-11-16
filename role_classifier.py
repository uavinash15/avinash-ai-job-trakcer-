"""
Role classification and job type categorization utility
Categorizes jobs into:
- Categories: 'Technical', 'IT', 'Non-Technical'
- Job Types: 'Part-time', 'Full-time'
"""
import re
from typing import Tuple

# Keywords to detect IT roles (Operations, Infrastructure, Support, Administration)
IT_ROLE_PATTERNS = [
    r'\bit support\b',
    r'\bhelpdesk\b',
    r'\bhelp desk\b',
    r'\bservice desk\b',
    r'\bdesktop support\b',
    r'\btechnical support\b',
    r'\btech support\b',
    r'\bsystem admin\b',
    r'\bsystem administrator\b',
    r'\bsysadmin\b',
    r'\blinux admin\b',
    r'\bwindows admin\b',
    r'\bnetwork engineer\b',
    r'\bnetwork admin\b',
    r'\bnetwork administrator\b',
    r'\bdatabase administrator\b',
    r'\bdba\b',
    r'\bcloud support\b',
    r'\bcybersecurity\b',
    r'\bcyber security\b',
    r'\binformation security\b',
    r'\bdevops\b',
    r'\bsre\b',
    r'\bsite reliability\b',
    r'\binfrastructure engineer\b',
    r'\bit analyst\b',
    r'\bit coordinator\b',
    r'\bit technician\b',
    r'\bit executive\b',
    r'\bit specialist\b'
]

# Keywords to detect Non-Technical roles
NON_TECH_ROLE_PATTERNS = [
    r'\bcontent writer\b',
    r'\bcontent writing\b',
    r'\bcopywriter\b',
    r'\bdata entry\b',
    r'\bdigital marketing\b',
    r'\bseo specialist\b',
    r'\bseo executive\b',
    r'\bsocial media\b',
    r'\bhuman resources\b',
    r'\bhr executive\b',
    r'\bhr recruiter\b',
    r'\btalent acquisition\b',
    r'\btalent sourcer\b',
    r'\brecruiter\b',
    r'\bcustomer service\b',
    r'\bcustomer support\b',
    r'\bchat support\b',
    r'\bvoice process\b',
    r'\bnon voice\b',
    r'\bbpo\b',
    r'\bkpo\b',
    r'\btelecaller\b',
    r'\bvirtual assistant\b',
    r'\boperations executive\b',
    r'\boperations assistant\b',
    r'\bbusiness development\b',
    r'\binside sales\b',
    r'\bsales executive\b',
    r'\bgraphic designer\b',
    r'\bvideo editor\b',
    r'\baccountant\b',
    r'\baccounts executive\b',
    r'\badmin executive\b',
    r'\boffice assistant\b'
]

# Keywords to detect Technical roles (Software Engineering, Data Science, AI/ML, QA/Testing)
TECHNICAL_ROLE_PATTERNS = [
    r'\bdata scientist\b',
    r'\bmachine learning\b',
    r'\bml engineer\b',
    r'\bai engineer\b',
    r'\bgenai\b',
    r'\bgenerative ai\b',
    r'\bllm\b',
    r'\bdeep learning\b',
    r'\bcomputer vision\b',
    r'\bnlp\b',
    r'\bmlops\b',
    r'\bdata engineer\b',
    r'\bdata analyst\b',
    r'\bprompt engineer\b',
    r'\bpython developer\b',
    r'\bpython\b',
    r'\bsoftware engineer\b',
    r'\bsoftware developer\b',
    r'\bbackend\b',
    r'\bfrontend\b',
    r'\bfull stack\b',
    r'\bweb developer\b',
    r'\bqa\b',
    r'\bquality assurance\b',
    r'\bsdet\b',
    r'\btest engineer\b',
    r'\btesting\b',
    r'\bautomation engineer\b'
]

PART_TIME_PATTERNS = [
    r'\bpart[- ]time\b',
    r'\bpart time\b',
    r'\bparttime\b',
    r'\bfreelance\b',
    r'\bhourly\b',
    r'\bweekend\b',
    r'\bcontract\s*\(part[- ]time\)\b'
]


def is_part_time(title: str = "", description: str = "", raw_job_type: str = "") -> bool:
    """Check if a job is part-time based on title, description, or job type"""
    combined = f"{(title or '').lower()} {(description or '').lower()} {(raw_job_type or '').lower()}"
    return any(re.search(pat, combined) for pat in PART_TIME_PATTERNS)


def classify_job_type(title: str = "", description: str = "", raw_job_type: str = "") -> str:
    """Classifies job type as 'Part-time' or 'Full-time'"""
    if is_part_time(title, description, raw_job_type):
        return "Part-time"
    return "Full-time"


def classify_role_category(title: str = "", description: str = "") -> str:
    """
    Classifies a role into 'Technical', 'IT', or 'Non-Technical'.
    Priority:
    1. Check IT patterns (Support, Admin, Helpdesk, Networking, DevOps)
    2. Check Non-Technical patterns (Content, Data Entry, Marketing, HR, Customer Support, etc.)
    3. Check Technical patterns (Data Science, ML, AI, Software Dev, QA)
    Defaults to 'Technical' if AI/Data/QA/Dev related, else 'Non-Technical'.
    """
    t = f"{(title or '').lower()} {(description or '').lower()}"
    title_lower = (title or '').lower()

    # Check non-technical patterns on title first
    for pat in NON_TECH_ROLE_PATTERNS:
        if re.search(pat, title_lower):
            return "Non-Technical"

    # Check IT patterns on title
    for pat in IT_ROLE_PATTERNS:
        if re.search(pat, title_lower):
            return "IT"

    # Check Technical patterns on title
    for pat in TECHNICAL_ROLE_PATTERNS:
        if re.search(pat, title_lower):
            return "Technical"

    # Secondary check on combined text if title was generic
    for pat in NON_TECH_ROLE_PATTERNS:
        if re.search(pat, t):
            return "Non-Technical"

    for pat in IT_ROLE_PATTERNS:
        if re.search(pat, t):
            return "IT"

    for pat in TECHNICAL_ROLE_PATTERNS:
        if re.search(pat, t):
            return "Technical"

    return "Technical"


def is_excluded_from_skill_tracker(title: str = "", description: str = "", job_type: str = "") -> bool:
    """
    Returns True if this job must be EXCLUDED from skill tracker sheets.
    Skill tracker sheets are dedicated strictly to Full-Time Core AI/Data Science (or QA) roles.
    Any Part-time job, IT support/infrastructure role, or Non-Technical role is excluded.
    """
    if is_part_time(title, description, job_type):
        return True

    category = classify_role_category(title, description)
    if category in ("Non-Technical", "IT"):
        return True

    return False
