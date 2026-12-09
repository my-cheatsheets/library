# Confluence

Searches a Confluence site for the pages where a term is spelled out, which is usually where it sits next to a bracket: `Xyz Service (XS)` or `XS (Xyz Service)`. It can also search for a guessed expansion, to count how often it's used, and read a page in full.

It works with Confluence Data Center and Server, and with Confluence Cloud.

## Config

```json
"intranet": {
  "type": "confluence",
  "root": "https://confluence.example.com",
  "credential": { "dpapi": "~/.confluence/pat.xml" },
  "spaces": []
}
```

| Field | What it holds |
|---|---|
| `root` | The site's address. For Data Center or Server, the address its pages start with, such as `https://confluence.example.com` or `https://example.com/confluence`. For Cloud, `https://<site>.atlassian.net/wiki`. |
| `credential` | Where the token is kept. See [Credentials](README.md#credentials). |
| `user` | Cloud only: the email address you sign in with. The token is then sent with it, as Cloud needs. Leave it out for Data Center and Server, which take a personal access token alone. |
| `spaces` | Optional: space keys to search, such as `["DOCS", "TEAM"]`. Every space you can see if empty. |

## The token

- **Data Center or Server:** a personal access token. Make one in Confluence from your profile picture, **Settings**, then **Personal Access Tokens**, **Create token**. It can read what you can read.
- **Cloud:** an API token, made at <https://id.atlassian.com/manage-profile/security/api-tokens>. Put your email address in `user`.

Save it encrypted, in PowerShell, in your own terminal:

```powershell
New-Item -ItemType Directory -Force "$HOME\.confluence" | Out-Null
Read-Host "Confluence token" -AsSecureString | Export-Clixml "$HOME\.confluence\pat.xml"
```

Then check it with `node <skill>/scripts/glossary.mjs sources`.

## Searching

```bash
node <skill>/scripts/glossary.mjs find intranet "XS"
node <skill>/scripts/glossary.mjs find intranet --phrase "Xyz Service"
node <skill>/scripts/glossary.mjs read intranet 123456
```

Each result shows its space, title, ref (the page id, for `read`) and an excerpt. Save the page's title and space as the meaning's `--ref`, and its address as `--url`.
