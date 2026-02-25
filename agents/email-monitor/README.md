# Multi-Inbox Email Monitor

Smart email monitoring for multiple contexts (coaching, school, personal) with intelligent routing and actions.

## Supported Inboxes

### 1. Tennis Coaching
- **Priority**: High
- **Keywords**: practice, match, game, tournament, schedule, cancelled, weather
- **Actions**: Calendar events, weather checks

### 2. School/Student
- **Priority**: Medium
- **Keywords**: assignment, deadline, exam, quiz, class, grade
- **Actions**: Calendar events, deadline tracking

## Setup

### Gmail Integration

1. Enable Gmail API access:
   - Go to https://console.cloud.google.com/
   - Create a project or use existing
   - Enable Gmail API
   - Create OAuth 2.0 credentials
   - Download `credentials.json`

2. Place credentials in this directory

3. Run first-time auth:
   ```bash
   python src/auth.py
   ```

### Multiple Accounts

To add more Gmail accounts:
1. Copy `credentials.json` to `credentials-[account-name].json`
2. Update `config.json` with new inbox entry
3. Run auth for each account

## Usage

### Manual Check
```bash
python src/monitor.py --inbox coaching --dry-run
```

### Add Custom Inbox
Edit `config.json`:
```json
{
  "id": "personal",
  "name": "Personal",
  "provider": "gmail",
  "label": "Personal",
  "keywords": ["appointment", "meeting"],
  "alert_conditions": {
    "direct_mention": true
  }
}
```

## Smart Features

- **Context-aware alerts**: Different notification styles per inbox
- **Deadline tracking**: Automatically flags approaching deadlines
- **Calendar integration**: Proposes events from email content
- **Weather checks**: For outdoor/coaching events
- **Priority routing**: High priority = immediate notification

## Privacy

- All email processing is local
- No email content sent to third parties
- Only metadata and summaries transmitted via notifications
