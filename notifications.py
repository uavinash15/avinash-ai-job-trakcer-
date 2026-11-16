"""
Notification system for new job alerts
"""
import requests
from typing import List, Dict
import config


class NotificationManager:
    def __init__(self):
        self.enabled = config.ENABLE_NOTIFICATIONS
    
    def send_notifications(self, new_jobs: List[Dict]):
        """Send notifications for new jobs"""
        if not self.enabled or not new_jobs:
            return
        
        for job in new_jobs:
            self._send_discord(job)
            self._send_slack(job)
            self._send_telegram(job)
    
    def _send_discord(self, job: Dict):
        """Send Discord notification"""
        if not config.DISCORD_WEBHOOK_URL:
            return
        
        try:
            embed = {
                "title": job['title'],
                "description": f"**{job['company']}** - {job['location']}",
                "url": job['url'],
                "color": 3447003,
                "fields": [
                    {
                        "name": "Portal",
                        "value": job['portal'].upper(),
                        "inline": True
                    },
                    {
                        "name": "Salary",
                        "value": job.get('salary', 'Not specified'),
                        "inline": True
                    }
                ],
                "timestamp": job.get('posted_date', '')
            }
            
            payload = {
                "embeds": [embed]
            }
            
            response = requests.post(
                config.DISCORD_WEBHOOK_URL,
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            
        except Exception as e:
            print(f"Error sending Discord notification: {e}")
    
    def _send_slack(self, job: Dict):
        """Send Slack notification"""
        if not config.SLACK_WEBHOOK_URL:
            return
        
        try:
            payload = {
                "text": f"🎯 New Job Alert!",
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": job['title']
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {
                                "type": "mrkdwn",
                                "text": f"*Company:*\n{job['company']}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Location:*\n{job['location']}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Portal:*\n{job['portal'].upper()}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": f"*Salary:*\n{job.get('salary', 'Not specified')}"
                            }
                        ]
                    },
                    {
                        "type": "actions",
                        "elements": [
                            {
                                "type": "button",
                                "text": {
                                    "type": "plain_text",
                                    "text": "View Job"
                                },
                                "url": job['url']
                            }
                        ]
                    }
                ]
            }
            
            response = requests.post(
                config.SLACK_WEBHOOK_URL,
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            
        except Exception as e:
            print(f"Error sending Slack notification: {e}")
    
    def _send_telegram(self, job: Dict):
        """Send Telegram notification"""
        if not config.TELEGRAM_BOT_TOKEN or not config.TELEGRAM_CHAT_ID:
            return
        
        try:
            message = f"""
🎯 *New Job Alert!*

*{job['title']}*
{job['company']} - {job['location']}

*Portal:* {job['portal'].upper()}
*Salary:* {job.get('salary', 'Not specified')}

[View Job]({job['url']})
"""
            
            payload = {
                "chat_id": config.TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True
            }
            
            url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            
        except Exception as e:
            print(f"Error sending Telegram notification: {e}")
