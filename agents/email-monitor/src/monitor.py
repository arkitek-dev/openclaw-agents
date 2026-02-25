#!/usr/bin/env python3
"""
Multi-Inbox Email Monitor
Tracks multiple Gmail accounts with context-aware alerting.
"""

import os
import json
import base64
import html
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pickle

SCOPES = ['https://www.googleapis.com/auth/gmail.modify']

class EmailMonitor:
    def __init__(self, config_path='config.json'):
        with open(config_path) as f:
            self.config = json.load(f)
        self.inboxes = self.config['inboxes']
    
    def get_service(self, inbox_id):
        """Get Gmail API service for specific inbox."""
        creds = None
        token_file = f'token-{inbox_id}.pickle'
        
        if os.path.exists(token_file):
            with open(token_file, 'rb') as token:
                creds = pickle.load(token)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    f'credentials-{inbox_id}.json', SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(token_file, 'wb') as token:
                pickle.dump(creds, token)
        
        return build('gmail', 'v1', credentials=creds)
    
    def check_inbox(self, inbox_config, dry_run=False):
        """Check specific inbox for important emails."""
        inbox_id = inbox_config['id']
        print(f"\n📧 Checking {inbox_config['name']}...")
        
        try:
            service = self.get_service(inbox_id)
        except Exception as e:
            print(f"❌ Could not connect to {inbox_id}: {e}")
            return []
        
        # Get recent emails (last check interval)
        minutes_ago = self.config.get('check_interval_minutes', 5)
        after_timestamp = int((datetime.now() - timedelta(minutes=minutes_ago)).timestamp())
        
        query = f'after:{after_timestamp}'
        if inbox_config.get('label'):
            query += f' label:{inbox_config["label"]}'
        
        results = service.users().messages().list(
            userId='me', q=query, maxResults=10
        ).execute()
        
        messages = results.get('messages', [])
        important_emails = []
        
        for msg in messages:
            email_data = self.process_email(service, msg['id'], inbox_config)
            if email_data and self.is_important(email_data, inbox_config):
                important_emails.append(email_data)
        
        return important_emails
    
    def process_email(self, service, msg_id, inbox_config):
        """Extract relevant data from email."""
        message = service.users().messages().get(
            userId='me', id=msg_id, format='full'
        ).execute()
        
        headers = message['payload']['headers']
        subject = self.get_header(headers, 'Subject')
        sender = self.get_header(headers, 'From')
        to = self.get_header(headers, 'To')
        date = self.get_header(headers, 'Date')
        
        # Get body
        body = self.get_body(message['payload'])
        
        return {
            'inbox_id': inbox_config['id'],
            'inbox_name': inbox_config['name'],
            'msg_id': msg_id,
            'subject': subject,
            'sender': sender,
            'to': to,
            'date': date,
            'body_preview': body[:500] if body else '',
            'priority': inbox_config.get('priority', 'normal'),
            'keywords_found': self.find_keywords(body + subject, inbox_config.get('keywords', []))
        }
    
    def get_header(self, headers, name):
        """Extract header value."""
        for header in headers:
            if header['name'] == name:
                return header['value']
        return ''
    
    def get_body(self, payload):
        """Extract email body text."""
        body = ''
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        body += base64.urlsafe_b64decode(data).decode('utf-8')
                elif part['mimeType'] == 'text/html':
                    data = part['body'].get('data', '')
                    if data:
                        html_content = base64.urlsafe_b64decode(data).decode('utf-8')
                        # Simple HTML stripping
                        import re
                        body += re.sub('<[^<]+?>', '', html_content)
        else:
            data = payload['body'].get('data', '')
            if data:
                body += base64.urlsafe_b64decode(data).decode('utf-8')
        
        return html.unescape(body)
    
    def find_keywords(self, text, keywords):
        """Find which keywords appear in text."""
        text_lower = text.lower()
        found = [kw for kw in keywords if kw.lower() in text_lower]
        return found
    
    def is_important(self, email_data, inbox_config):
        """Determine if email is important based on inbox rules."""
        conditions = inbox_config.get('alert_conditions', {})
        
        # Check keywords
        if conditions.get('keywords') and email_data['keywords_found']:
            return True
        
        # Could add more logic here:
        # - Direct mentions
        # - Reply chain detection
        # - Sender domain checking
        # - Deadline proximity
        
        return False
    
    def run(self, dry_run=False):
        """Check all configured inboxes."""
        all_important = []
        
        for inbox in self.inboxes:
            emails = self.check_inbox(inbox, dry_run)
            all_important.extend(emails)
        
        return all_important
    
    def generate_notification(self, emails):
        """Generate notification text from important emails."""
        if not emails:
            return None
        
        notifications = []
        
        # Group by inbox
        by_inbox = {}
        for email in emails:
            inbox_name = email['inbox_name']
            if inbox_name not in by_inbox:
                by_inbox[inbox_name] = []
            by_inbox[inbox_name].append(email)
        
        for inbox_name, inbox_emails in by_inbox.items():
            notifications.append(f"\n📧 **{inbox_name}** ({len(inbox_emails)} new)")
            
            for email in inbox_emails:
                priority_emoji = "🔴" if email['priority'] == 'high' else "🟡"
                notifications.append(
                    f"{priority_emoji} **{email['subject']}**\n"
                    f"   From: {email['sender']}\n"
                    f"   Keywords: {', '.join(email['keywords_found'][:3])}"
                )
                
                # Suggest calendar event if applicable
                if self.should_create_event(email):
                    notifications.append(f"   💡 *Calendar event suggested*")
        
        return '\n'.join(notifications)
    
    def should_create_event(self, email):
        """Check if email suggests a calendar event."""
        event_keywords = ['practice', 'match', 'game', 'tournament', 'exam', 'deadline', 'meeting']
        text = (email['subject'] + email['body_preview']).lower()
        return any(kw in text for kw in event_keywords)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Multi-inbox email monitor')
    parser.add_argument('--dry-run', action='store_true', help='Check without marking as read')
    parser.add_argument('--inbox', help='Check specific inbox only')
    args = parser.parse_args()
    
    monitor = EmailMonitor()
    
    if args.inbox:
        inbox_config = next((i for i in monitor.inboxes if i['id'] == args.inbox), None)
        if inbox_config:
            emails = monitor.check_inbox(inbox_config, args.dry_run)
        else:
            print(f"Inbox '{args.inbox}' not found")
            return
    else:
        emails = monitor.run(args.dry_run)
    
    notification = monitor.generate_notification(emails)
    if notification:
        print(notification)
        # Here you would send to Telegram
        # send_telegram(notification)
    else:
        print("No important emails found")


if __name__ == '__main__':
    main()
