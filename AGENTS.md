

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
Each part has title, left/right panels, and optional text (below title.)

<n>
title: ex6 = explicit.
text: In ex6, you control every single token. Nothing is hidden. View or change the context window at any point.
left-panel: claude-code, saying "reply with test 123.". Claude-code uses like 40k tokens.
right-panel: ex6, saying "reply with test 123.". ex6 uses like 40 tokens.
</n>

<n>
title: Built-in TUI:
text: (what's more readable to you?)
left-panel: claude-code: Shows a tonne of bash calls in a super tall panel, highly unreadable
right-panel: ex6: shows bash-calls, easy to read
</n>

<n>
title: multiple agents, natively.
left: Show multiple agents running.
right: "You can also see subagents!" Show subagents running, and inspect their ctx windows
</n>

<n>
title: fully scriptable
left: show a basic 
</n>

<n>
</n>


## Your job as an agent:
you should boot up instances of claude-code AND ex6, and take recordings/screenshots of them operating, and save stuff as gifs/pngs.
picture or video is worth 1000 words.
(NOTE: disable my claude-code extensions before running.)

Show, don't tell.


## Tech stack:
- Plain static HTML/CSS. No framework, no build step, near-zero JS (only play/pause videos on scroll).
- Monospace font everywhere (system `ui-monospace` stack, nothing downloaded).
- Recordings: VHS (charmbracelet/vhs) `.tape` scripts -> webm (video) + png (stills). Run inside WSL (Ubuntu): `vhs tapes/<name>.tape` from repo root.
- Ship webm, not gif (gifs of terminals are 10-50x larger).
- claude-code recordings use `CLAUDE_CONFIG_DIR=/tmp/ex6-demo/claude-clean` so user extensions/MCP/CLAUDE.md stay disabled.
- Hosting: GitHub Pages / Cloudflare Pages (static).

## Layout:
- `index.html`: the whole page. One `<section>` per feature, `.split` = left/right panels.
- `style.css`: dark theme; colors in `:root` vars.
- `tapes/`: one `.tape` per panel, named `<section>-<side>.tape` (eg `explicit-cc`, `explicit-ex6`). All `Source tapes/_settings.tape` so both sides match in size/font/theme.
- `media/`: generated output from tapes. Filenames match tape names; `index.html` references them.


