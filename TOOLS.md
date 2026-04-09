# TOOLS.md - Local Notes

Skills define _how_ tools work. This file is for _your_ specifics — the stuff that's unique to your setup.

## What Goes Here

Things like:

- Camera names and locations
- SSH hosts and aliases
- Preferred voices for TTS
- Speaker/room names
- Device nicknames
- Anything environment-specific

## Examples

```markdown
### Cameras

- living-room → Main area, 180° wide angle
- front-door → Entrance, motion-triggered

### SSH

- home-server → 192.168.1.100, user: admin

### TTS

- Preferred voice: "Nova" (warm, slightly British)
- Default speaker: Kitchen HomePod
```

## Why Separate?

Skills are shared. Your setup is yours. Keeping them apart means you can update skills without losing your notes, and share skills without leaking your infrastructure.

---

## Google Workspace (gog CLI)

- **gog binary path**: ~/.local/bin/gog
- **gog version**: v0.11.0
- **Keyring password**: openclaw123 (set via GOG_KEYRING_PASSWORD env var)
- **Authorized account**: de.husnain@gmail.com
- **OAuth client**: 365732126645-r4kg2km82g1b8mm5vl52lj2a9vk33252.apps.googleusercontent.com
- **Project**: lofty-dynamics-492705-f8
- **Enabled APIs**: Gmail, Calendar, Drive, Contacts, Sheets, Docs, Slides, Tasks, Forms, Chat, Classroom, AppScript, People

## Telegram

- **Bot token**: Configured (bot @jarvis_codes_bot)
- **User ID**: 6850026070
- **Test contact**: Taha 31G (+923075945436) - needs username/userID, not phone number
- **Test username**: @hussainnaqvee (not working - user may not have started bot)

## GitHub

- **GitHub CLI (gh) path**: ~/.local/bin/gh
- **GitHub CLI version**: v2.89.0
- **Authenticated account**: dehusnain-collab
- **Token scopes**: Full access (admin, repo, user, workflow, etc.)
- **Token**: [REDACTED - GitHub Personal Access Token]

Add whatever helps you do your job. This is your cheat sheet.
