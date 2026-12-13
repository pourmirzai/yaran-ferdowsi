# Yaran Ferdowsi (یاران فردوسی)

[راهنمای فارسی](README.md)

Yaran Ferdowsi is an Agent Skill for Persian writing, English–Persian translation, editing, and right-to-left interfaces. Ferdowsi narrates the workshop. Ten companions bring different questions to a draft: does a promise have evidence, does the translation preserve uncertainty, and can a reader follow a number across a line of Persian?

The voices are original interpretations. The [workshop notes in Persian](docs/workshop.md) connect them to literary works, interviews, and calligraphy.

## Try it

Address the workshop as `yaran`, `ferdowsi`, `yf`, or «یاران فردوسی رو صدا کن». Recognition depends on the client and model.

> yf, translate “Your payment may take a few minutes to appear” into Persian. Return only the translation.

Example: «ممکن است چند دقیقه طول بکشد تا پرداختتان نمایش داده شود.»

When reviewing a repository, the skill focuses on Persian wording and rendering. It follows the host workspace’s rules for delegation.

For a general review the narrator first checks applicable `AGENTS.md` instructions and the README for the requested area. You get a numbered list of [ten companions and their commands](README.md#کدام-یاران-به-کار-این-مخزن-میآیند) tailored to the project. Choose by name or number, ask for everyone, or let the narrator choose. Naming a specialist or a specific task up front skips this step.

Use `yf design` or the ZCode plugin command `/miremad` for a visual review limited to Persian typography, RTL reading order and mixed-script data. Mir Emad keeps the wording intact and distinguishes observed layout issues from things to check in a browser.

Reviews combine the selected voices into one short report. Each finding identifies where to look, what to change and how to check the result. Ask for “مختصر” for a 70-word limit or request a compact table of all findings.

## Install

Run this in the destination project with Node.js 22.20 or newer and npm:

```sh
npx skills add pourmirzai/yaran-ferdowsi --skill yaran-ferdowsi
```

To install from a local copy, replace the path and keep only the clients you use:

```sh
npx skills add "/path/to/yaran-ferdowsi" --skill yaran-ferdowsi --agent codex opencode claude-code cursor gemini-cli -y --copy
```

Repeat the command to refresh the copy. For manual installation, copy [the entire skill directory](skills/yaran-ferdowsi/) into your client's skills directory. The bundled scripts require Python 3.10 or newer.

| Client | Verified locally | Model session |
|---|---|---|
| ZCode | Plugin upgrade and discovery of `/yaran`, `/ferdowsi`, `/yf` and ten specialist commands | Testing in progress |
| Claude Code | Skill copy and separate local plugin installation | Untested |
| Codex, OpenCode, Cursor, Gemini CLI | CLI installation and file comparison in the shared `.agents/skills` directory | Untested |

For a local plugin marketplace, run `python3 tools/stage_plugin.py /path/to/new-directory` from the repository root. Choose a new directory outside the checkout and add that directory as the marketplace. Install `yaran-ferdowsi@yaran-ferdowsi`. Some clients copy the whole marketplace directory, including private files from a working checkout.

## Development and credits

You may fork, adapt, and share the skill for free under the [No-Sale License](LICENSE). Retain the license and [NOTICE](NOTICE), identify changes, and keep the same terms. You may charge for your own work produced with the skill. Selling the skill or a modified version, including in paid bundles or subscriptions, requires separate written permission.

Pull requests are welcome. See the [contributing guidelines](CONTRIBUTING.md), [conversation scenarios](evals/workshop.md), [research notes](docs/research.md), and [acknowledgments](README.md#از-چه-کسانی-آموختیم).
