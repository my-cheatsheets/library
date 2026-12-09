# Sources

A source is somewhere terms are looked up, such as a wiki or a documentation site. Each is configured under `sources` in `data/config.json`, by a name of your choosing: lowercase letters, numbers and hyphens, up to 30 characters, such as `wikipedia`, `intranet` or `team-docs`. The name is recorded with each meaning saved from that source, and becomes the entry's tag on the cheat sheet, unless the source has a `tag` of its own.

The order of `sources` is the order they're searched and shown.

## Configuring a source

| Field | What it holds |
|---|---|
| `type` | The script that searches it: `sources/<type>.mjs`, such as `confluence` or `wikipedia`. Several sources can have the same type, such as two Confluence sites. |
| `root` | Where it is: the site's address, or whatever the script needs to find it. |
| `credential` | Where its secret is kept, if it needs one. It's never the secret itself. See below. |
| `instructions` | Optional: how to search it, in plain words, for Claude to follow. A source with instructions and no `type` has no script: Claude searches it with its own tools, such as the `web-fetch` agent, a search tool or an MCP server. With a `type`, they're shown before the script's results, as tips. |
| `tag` | Optional: the tag on the cheat sheet, up to 30 characters. The source's name if not given. |

A type can take more fields of its own, such as `spaces` for Confluence. Its notes, `sources/<type>.md`, list them.

Check the sources with `node <skill>/scripts/glossary.mjs sources`. It reads each credential, without showing it, to check it can be read.

## Credentials

A source's `credential` says where its secret is kept. The config never holds a secret, so it's safe to keep but not to share, as it names your sites.

| Kind | Example | What it is |
|---|---|---|
| `dpapi` | `{ "dpapi": "~/.example/token.xml" }` | Windows: a file encrypted with Windows' Data Protection API, which only you, on this machine, can decrypt |
| `env` | `{ "env": "EXAMPLE_TOKEN" }` | An environment variable |
| `command` | `{ "command": ["security", "find-generic-password", "-w", "-s", "example-token"] }` | A program that prints the secret, such as macOS's keychain or a password manager's CLI, such as `["op", "read", "op://Private/Example/token"]` |

### Saving a secret with Windows' Data Protection API

Run this yourself in PowerShell, not through Claude, so the secret never passes through the chat. It asks for the secret without showing it, and saves it encrypted:

```powershell
New-Item -ItemType Directory -Force "$HOME\.example" | Out-Null
Read-Host "Token" -AsSecureString | Export-Clixml "$HOME\.example\token.xml"
```

Then set the source's credential to `{ "dpapi": "~/.example/token.xml" }`. The file can only be decrypted by the same Windows user on the same machine, so make it again on a new machine, or when the token changes.

To check it, without showing the token:

```powershell
[System.Net.NetworkCredential]::new('', (Import-Clixml "$HOME\.example\token.xml")).Password.Length
```

## Adding a type of source

Write `sources/<type>.mjs`, with these exports, and `sources/<type>.md` with how to set it up:

```js
// Whether it needs a credential. `glossary.mjs sources` checks one is configured and readable.
export const needsCredential = true;

// Problems with a source's config, such as a missing root: a list of messages, empty when it's fine.
export function check(source) { return []; }

// Searches for a term, a guessed expansion (`phrase`), or both. Returns one or more queries, each with its
// results. `ref` is whatever `read` needs to fetch that result, such as a page id or title.
export async function find({ term, phrase, limit }, source, ctx) {
  return [{ query: "...", total: 3, results: [{ title, ref, url, where, excerpt }] }];
}

// Optional: one result in full, as plain text.
export async function read(ref, source, ctx) {
  return { title, url, where, text };
}
```

`source` is the source's config. `ctx.secret()` returns its secret, read from its `credential`: send it only to the source, and never print it or put it in an error message. Send `ctx.userAgent` as the `User-Agent` header.

`confluence.mjs` and `wikipedia.mjs` are reference implementations: one that needs a credential, and one that doesn't.
