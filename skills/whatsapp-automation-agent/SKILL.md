---
name: whatsapp-automation-agent
description: |
  Enable OpenClaw to interact with WhatsApp by sending/receiving messages, managing contacts, and executing commands via WhatsApp or Telegram. Supports core messaging, contact lookup, and cross-platform command reception.
version: 1.0.0
author: Husnain
tags: [whatsapp, messaging, automation, communication, bot]
---

# WhatsApp Automation Skill

## Purpose

This skill enables OpenClaw to interact with WhatsApp as a full-featured messaging agent. It allows sending and receiving messages, accessing contacts, and executing commands via WhatsApp or Telegram.

## Core Capabilities (v1.0)

### 1. Messaging

*   Send text messages to any contact by name or phone number.
*   Receive and parse incoming text messages.
*   Reply to messages.
*   Basic support for sending media (images) and receiving media (if API allows).

### 2. Contact Management

*   Fetch contact list.
*   Search contacts by name or number.
*   Resolve ambiguous names by prompting the user for clarification.

### 3. Cross-Platform Command Execution

*   Accept commands from:
    *   WhatsApp
    *   Telegram
*   Examples:
    *   "Send message to Ali: meeting at 5"
    *   "Message John on WhatsApp: deploy completed"

### 4. Safety & Constraints

*   Do not send messages without explicit user instruction.
*   Confirm before sending bulk/broadcast messages.
*   Handle API rate limits gracefully.
*   Log all outgoing messages for audit.

## Execution Flow Outline

1.  Receive command (from WhatsApp or Telegram).
2.  Parse intent (e.g., `send_message`, `fetch_contact`, `reply`).
3.  Resolve contact (match name to phone number, handle ambiguity).
4.  Execute action via WhatsApp API (or integrated library).
5.  Return result to user (via the originating channel, or as specified).

## Required Resources (Implementation Notes)

*   **WhatsApp API/Library**: Requires a method for interacting with WhatsApp (e.g., WhatsApp Business API, or a chosen third-party library/service).
*   **Telegram Integration**: Utilizes existing OpenClaw Telegram capabilities.
*   **Contact Resolution**: Logic for matching names to numbers and handling duplicates/ambiguities.

## Future Considerations (Beyond v1.0)

*   Advanced media handling (audio, video, documents)
*   Group chat management (creation, joining, messaging)
*   Status updates
*   Automation workflows (task creation, API triggers, scheduling, broadcasting)
*   Maintaining conversation history and context for follow-up commands

---

**Note on WhatsApp API**: The primary integration approach should be via the official WhatsApp Business API (Cloud API preferred) for stability and reliability. An automation layer should be considered only as a fallback if direct API access is not feasible or compliant with terms of service.
