---
name: slack-automation-skill
description: |
  Enable OpenClaw to interact with Slack workspaces by posting messages, reading channel messages, and replying to threads. Use when the user asks to interact with Slack, post messages to channels, read recent messages, or reply to threads. Triggers on phrases like "post to Slack", "Slack message", "Slack channel", "fetch Slack messages", or "reply in Slack".
version: 1.0.0
author: Husnain
tags: [slack, messaging, automation, communication, workspace]
---

# Slack Automation Skill

## Purpose

This skill enables OpenClaw to interact with Slack workspaces as a bot. It allows posting messages to channels, reading recent messages from channels, and replying to threads using the Slack API.

## Prerequisites

### Slack App Configuration

The skill requires a Slack app configured with:

1. **App Token (Socket Mode)**: `xapp-...` - Used for Socket Mode connections (if needed for real-time events)
2. **Bot Token**: `xoxb-...` - Used for API calls (posting messages, reading channels)

### Environment Variables

Set these environment variables for authentication:

```bash
export SLACK_BOT_TOKEN=xoxb-your-bot-token-here
export SLACK_APP_TOKEN=xapp-your-app-token-here  # Optional for Socket Mode
```

Or configure them in OpenClaw's environment/configuration.

## Core Capabilities

### 1. Post Messages to Channels
- Post messages to any public or private channel the bot has access to
- Support for formatting (markdown-like formatting, emojis, mentions)
- Thread support (reply to existing threads)

### 2. Read Channel Messages
- Fetch recent messages from a channel
- Support for pagination and filtering

### 3. Reply to Threads
- Reply to specific threads using thread_ts (timestamp)
- Maintain conversation context in threads

### 4. Error Handling
- Handle missing channels or permissions
- Gracefully handle token issues
- Provide clear error messages

## Execution Flow

When this skill is triggered, follow these steps:

### Step 1: Parse the Request
- Identify the action: `post_message`, `read_messages`, or `reply_to_thread`
- Extract the target channel (e.g., `#general`, `C1234567890`)
- Extract the message content or query parameters
- For thread replies, identify the `thread_ts` (thread timestamp)

### Step 2: Validate Inputs
- Ensure required tokens are available (`SLACK_BOT_TOKEN` is mandatory)
- Validate channel format (starts with `#` for channel names or `C` for channel IDs)
- Check message content is not empty for post operations

### Step 3: Execute Slack API Call

#### For Posting Messages:
```javascript
// Example using Node.js @slack/web-api
const { WebClient } = require('@slack/web-api');
const slackClient = new WebClient(process.env.SLACK_BOT_TOKEN);

const result = await slackClient.chat.postMessage({
  channel: channelId,
  text: messageText,
  thread_ts: threadTimestamp, // Optional for thread replies
  mrkdwn: true
});
```

#### For Reading Messages:
```javascript
const result = await slackClient.conversations.history({
  channel: channelId,
  limit: 20 // Number of messages to fetch
});
```

### Step 4: Handle Response
- For successful posts: Return confirmation with message timestamp (`ts`)
- For message reads: Return formatted list of recent messages
- For errors: Provide clear error message and suggest fixes

### Step 5: Return Result to User
- Format a user-friendly confirmation
- Include relevant IDs (message `ts`, channel ID) for reference
- Log the action for audit purposes

## Error Handling

### Common Errors and Solutions:

1. **"channel_not_found"**: 
   - Verify the channel exists and the bot is a member
   - Check if using channel name vs. channel ID
   - Solution: Use `conversations.list` to find correct channel ID

2. **"not_in_channel"**:
   - The bot needs to be invited to the channel
   - Solution: Invite the bot to the channel first

3. **"invalid_auth"**:
   - Bot token is invalid or expired
   - Solution: Regenerate bot token in Slack app settings

4. **"missing_scope"**:
   - Bot lacks required OAuth scopes
   - Solution: Add required scopes in Slack app configuration

## Example Use Cases

### Example 1: Post Message to Channel
**User Request**: "Post a message to Slack #general: Deployment completed successfully."

**Agent Action**:
1. Parse: action=`post_message`, channel=`#general`, text=`Deployment completed successfully.`
2. Resolve `#general` to channel ID (e.g., `C1234567890`)
3. Call `chat.postMessage` with channel ID and text
4. Return: "Message posted to #general (ts: 1234567890.123456)"

### Example 2: Reply to Thread
**User Request**: "Reply in Slack to the thread about ticket #123 with status update."

**Agent Action**:
1. Parse: action=`reply_to_thread`, need to identify thread_ts
2. May need to search for thread about "ticket #123" first
3. Call `chat.postMessage` with thread_ts
4. Return: "Replied to thread (ts: 1234567890.123456)"

### Example 3: Fetch Recent Messages
**User Request**: "Fetch recent messages from Slack channel #dev."

**Agent Action**:
1. Parse: action=`read_messages`, channel=`#dev`
2. Resolve `#dev` to channel ID
3. Call `conversations.history` with limit=20
4. Return formatted list of recent messages

## Natural Language Triggers

Use this skill when the user mentions:
- "Slack" + "post" / "send" / "message"
- "Slack channel" + "update" / "notify"
- "Slack" + "read" / "fetch" / "recent messages"
- "Slack thread" + "reply" / "respond"
- "Notify team on Slack"
- "Check Slack channel"

## Configuration Reference

### Required OAuth Scopes:
- `channels:read` (for public channels)
- `groups:read` (for private channels)
- `chat:write` (for posting messages)
- `chat:write.public` (for posting to public channels)
- `channels:history` (for reading message history)

### Slack App Manifest (example):
```yaml
display_information:
  name: OpenClaw Bot
features:
  bot_user:
    display_name: OpenClaw Bot
    always_online: true
oauth_config:
  scopes:
    bot:
      - channels:read
      - groups:read
      - chat:write
      - chat:write.public
      - channels:history
settings:
  org_deploy_enabled: false
  socket_mode_enabled: true
  token_rotation_enabled: false
```

## Notes

- Always prefer channel IDs over channel names for reliability
- Thread timestamps (`thread_ts`) are essential for thread replies
- The bot must be installed in the workspace and invited to relevant channels
- Rate limiting: Slack API has rate limits (Tier 2: 20+ requests per minute)
- For production use, implement retry logic for rate limits

## Related Resources

- [Slack API Documentation](https://api.slack.com/)
- [@slack/web-api Node.js Library](https://slack.dev/node-slack-sdk/web-api)
- [Slack App Configuration Guide](https://api.slack.com/authentication/basics)
