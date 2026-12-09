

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
- Monospace everywhere: JetBrains Mono (Google Fonts), system mono fallback.
- Visual identity: ASCII/terminal. Green on near-black. ASCII logo in `<pre>`, TUI boxes with `[ title ]` on the border, `──` rules, vim statusline footer. Polish (spacing, hierarchy) can borrow from sites like pi.dev, but never their look.
- Recordings: VHS (charmbracelet/vhs) `.tape` scripts -> webm (video) + png (stills). Ship webm, not gif.
- Hosting: GitHub Pages / Cloudflare Pages (static).

## Recording workflow (native Windows, no WSL):
- Tools: `vhs.exe` + `ttyd.exe` in `C:/_INSTALLS/vhs` (prepend to PATH: `export PATH="/c/_INSTALLS/vhs:$PATH"`). ffmpeg + Chrome already installed.
- Prep: `py tapes/setup.py [demo ...]` copies `demo/<name>/` to `%TEMP%/ex6-demo/<name>/` and git-inits it (ex6 crashes outside a git repo). Pass only your demo's name when other demos may be recording.
- Record: `vhs tapes/<name>.tape` from repo root. Tapes use `Set Shell "cmd"`, so commands in tapes are cmd syntax.
- Check: always `read_image` the Screenshot pngs before calling a recording done.
- ex6: `ex6` on PATH (= `py C:\_PROGRAMMING\LLMS\ex6\ex6.py`). Its docs: `C:/_PROGRAMMING/LLMS/ex6/AGENTS.md`. Starts in NORMAL: type `i` before the prompt. Demo agents live in `demo/<name>/_ex6/*.py` (project plugins; loaded on boot).
  - `/dmp` dumps the current context to `%APPDATA%\ex6\logs\<project>-<hash>\context_dump.txt`.
  - No quit command: `/crash` exits (do it inside `Hide`).
  - Use `invoke_llm=invoke_openrouter` (from `_ex6.provider_openrouter`) when exact token counts matter; the default anthropic backend runs through `claude -p`, which adds a little hidden overhead.
- claude-code: run with `set CLAUDE_CONFIG_DIR=%TEMP%\ex6-demo\claude-clean&& set ENABLE_CLAUDEAI_MCP_SERVERS=false&& set DISABLE_AUTOUPDATER=1&& ...`. This is a stock config: none of the user's CLAUDE.md, plugins, statusline, account-synced skills or connectors. Never touch `~/.claude`.
- Parallel demos: each demo owns only its own `demo/<name>/`, `tapes/<name>-*.tape` and `media/<name>*`. Don't edit `index.html`/`style.css`; report the media filenames instead.

## Layout:
- `index.html`: the whole page. One `<section>` per feature, `.split` = left/right panels.
- `style.css`: dark theme; colors in `:root` vars.
- `tapes/`: one `.tape` per panel, named `<section>-<side>.tape` (eg `explicit-cc`, `explicit-ex6`). All `Source tapes/_settings.tape` so both sides match in size/font/theme.
- `media/`: generated output from tapes. Filenames match tape names; `index.html` references them.
- `demo/<name>/`: the project each demo runs in (its `_ex6/` plugins, seed files). Copied to `%TEMP%` by `tapes/setup.py`.


