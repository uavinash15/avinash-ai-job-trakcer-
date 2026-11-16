"""
Generates recruiter outreach email drafts.
Does NOT send anything - drafts are returned for human review.
"""
from typing import Dict
import config

EMAIL_TEMPLATE = """Hi {recruiter_name},

I hope you're having a great week! I recently came across the {job_title} opening (Job ID: {job_id}) and am very interested in joining the {company} team. 

With {years_experience} years of experience in {top_skills}, including {achievement}, I believe my background heavily aligns with what your team is building. 

I have attached my tailored resume for your review. Would you be open to a brief chat, or potentially willing to refer me for this role? I would greatly appreciate any guidance or support.

Here is the link to the role for reference: {job_url}

Thank you for your time and consideration!

Best regards,
{my_name}
{my_phone}
{my_email}
{my_linkedin}
{my_portfolio}
"""


def draft_email(job: Dict, recruiter: Dict) -> Dict:
    recruiter_name = recruiter.get('name') or 'Hiring Team'

    subject = f"Referral Request: {job['title']} - {config.MY_NAME} | {config.MY_YEARS_EXPERIENCE} YOE"

    body = EMAIL_TEMPLATE.format(
        recruiter_name=recruiter_name,
        job_title=job['title'],
        job_id=job.get('job_id', 'N/A'),
        company=job['company'],
        job_url=job.get('url', 'N/A'),
        years_experience=config.MY_YEARS_EXPERIENCE,
        top_skills=config.MY_TOP_SKILLS,
        achievement=config.MY_KEY_ACHIEVEMENT,
        my_name=config.MY_NAME,
        my_phone=config.MY_PHONE,
        my_email=config.MY_EMAIL,
        my_linkedin=config.MY_LINKEDIN,
        my_portfolio=config.MY_PORTFOLIO,
    )

    return {
        'to': recruiter['email'],
        'subject': subject,
        'body': body,
        'source': recruiter.get('source'),
        'verified': recruiter.get('verified', True),
    }
