

# ex6 website:
A landing page and website for my open-source coding harness, called "ex6".
It's a single python file, no pip install, just copy the file directly.

See it at C:\_PROGRAMMING\LLMS\ex6\ex6.py


## What is ex6?
"ex6 is like vim for coding harnesses".

Key features / core values:
- Explicit context window: You set every token, and you see every token.
- Multiple agents: Control many agents from 1 control plane
- Better UX for tool-calls; (compare claude-code TUI VS ex6, ex6 is way better)
- Fully scriptable. Full control over everything: rendering, 
- Fits in one python file, less than 5000 lines of code.


## Website style:
- dark-themed
- ASCII-based
- hyper minimahyper minimalisic: Barely any text, simple colors.

## Landing page structure:
Top title thing: "ex6", in cool ascii art or smthn.
Below that, text:  "an agent harness that feels like vim"


Then, middle-part is composed of multiple pages or something, showcases each benefit, with left-right split panel side-by-side comparison.
Each `<n>` section is a section of the page demonstrating an ex6 feature.
Each section has different stuff in it:

<n>
title: Why a new harness..?
text: Context-management is really important... but most harnesses hide it away. Watch this:
left-panel: claude-code image, saying "reply with test 123." The agent replies.
right-panel: ex6, saying "reply with test 123.". the agent replies.

Then, add buttons below that, saying "[Show context]", one below each panel.
The buttons open up a full-screen overlay showing the WHOLE context window in plaintext.
for claude-code, the tokens don't need to be entirely accurate; we just need to show roughly how big.
for ex6, the ctx window should have like maximum of 50 tokens.
</n>

<n>
title: multiple agents, natively.
left: Show multiple agents running.
right: "You can also see subagents!" Show subagents running, and inspect their ctx windows.
</n>

<n>
title: fully scriptable
left: show a python code-block for animated rainbow text
right: rainbow text animated
(we should already have a `tapes/` section for this)
</n>

<n>
title: And I mean FULLY SCRIPTABLE:
left: show a game of colored pong being played in ex6
right: show a basic ascii DOOM-like game being played in ex6
</n>


## Your job as an agent:
you should boot up instances of claude-code AND ex6, and take recordings/screenshots of them operating, and save stuff as gifs/pngs.
picture or video is worth 1000 words.
(NOTE: disable my claude-code extensions before running.)

Show, don't tell.


## Tech stack:
- Static HTML/CSS. No framework, no build step.
- Pictures by default (png). Video (webm) only where motion matters: subagents, rainbow plugin, pong/doom.
- Screenshots are taken with VHS `.tape` scripts.

## Rules:
- After any change to the page, screenshot it with headless Chrome and look at it.
- Look at every screenshot before calling a recording done.
- Never touch `~/.claude`.

## Recording:
- `export PATH="/c/_INSTALLS/vhs:$PATH"`
- `py tapes/setup.py <demo>`, then `vhs tapes/<name>.tape`.
- If `tapes/<name>.py` exists, run that instead (does setup + vhs + post-processing): `py tapes/<name>.py`.
- claude-code runs with a clean config made by `setup.py` (no extensions).

## Files:
- `index.html`, `style.css`: the page.
- `demo/<name>/`: the project a demo runs in.
- `tapes/<name>.tape` -> `media/<name>.png`
- `media/ctx-*.js`: full context windows (JS array of {role, name, text} blocks) shown by the [Show context] overlays. JS, not fetch, so it works from file://.
