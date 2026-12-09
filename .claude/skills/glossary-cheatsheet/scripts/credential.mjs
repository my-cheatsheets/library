// Reads a source's secret, such as an API token, from where its "credential" says it's kept.
// The secret is only ever returned to the source's script: never print it or put it in an error.
//
//   { "dpapi": "~/.example/token.xml" }   Windows only: a SecureString saved with Export-Clixml, which only the
//                                          same Windows user on the same machine can decrypt.
//   { "env": "EXAMPLE_TOKEN" }            an environment variable
//   { "command": ["op", "read", "op://Private/Example/token"] }
//                                          a program that prints the secret, such as a password manager's CLI
//                                          or macOS's `security find-generic-password -w -s <name>`
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

export const home = (p) => (p === "~" || /^~[\\/]/.test(p) ? join(homedir(), p.slice(1)) : p);

/** A short description of where the secret is kept, safe to print. */
export function describeCredential(c) {
  if (!c) return "none";
  if (c.dpapi) return `DPAPI file ${c.dpapi}`;
  if (c.env) return `environment variable ${c.env}`;
  if (c.command) return `command ${c.command[0]}`;
  return "unknown kind";
}

export function readSecret(c) {
  if (!c) throw new Error("This source has no credential configured.");
  if (c.env) {
    const v = process.env[c.env];
    if (!v) throw new Error(`The environment variable ${c.env} isn't set.`);
    return v;
  }
  if (c.dpapi) {
    if (process.platform !== "win32") throw new Error("A dpapi credential can only be read on Windows.");
    const file = home(c.dpapi);
    if (!existsSync(file)) throw new Error(`There's no credential file at ${file}. See the source's setup notes to make one.`);
    // The path goes in an environment variable, not the command, so no path can change the command.
    const ps = "[Console]::Out.Write([System.Net.NetworkCredential]::new('', (Import-Clixml -LiteralPath $env:GLOSSARY_SECRET_FILE)).Password)";
    const r = spawnSync("powershell", ["-NoProfile", "-NonInteractive", "-Command", ps], {
      env: { ...process.env, GLOSSARY_SECRET_FILE: file },
      encoding: "utf8",
      windowsHide: true
    });
    if (r.status !== 0 || !r.stdout) throw new Error(`Couldn't decrypt ${file}. It can only be read by the Windows user who made it, on the same machine.`);
    return r.stdout;
  }
  if (c.command) {
    const [cmd, ...args] = c.command;
    const r = spawnSync(cmd, args, { encoding: "utf8", windowsHide: true });
    if (r.status !== 0 || !r.stdout?.trim()) throw new Error(`The credential command ${cmd} failed (exit ${r.status ?? r.error?.code}).`);
    return r.stdout.trim();
  }
  throw new Error(`Unknown credential ${JSON.stringify(Object.keys(c))}: use dpapi, env or command.`);
}
