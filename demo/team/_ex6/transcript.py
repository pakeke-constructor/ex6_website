# Seeds sol-writer with a finished session (edit_file + bash calls) for the team.png screenshot. Nothing runs.
import ex6
from _ex6 import tool_summaries

RM_CMD = '''    elif cmd == "rm":
        items.pop(int(args[0]))
        store.save(items)'''

RM_TEST = '''    def test_rm(self):
        run("add", "a"); run("add", "b")
        run("rm", "0")
        self.assertEqual(store.load(), ["b"])'''

TURNS = [
    ("Adding `rm <n>`, then a test.", [
        ("read_file", {"path": "todo.py"}, "def main(argv):\n" * 38),
        ("edit_file", {"file": "todo.py", "search": '    elif cmd == "done":', "replace": RM_CMD + '\n    elif cmd == "done":'}, "Updated todo.py"),
        ("edit_file", {"file": "test_todo.py", "search": "    def test_done(self):", "replace": RM_TEST + "\n\n    def test_done(self):"}, "Updated test_todo.py"),
        ("bash", {"command": "py -m unittest -q"}, "! running tests", "FAILED (errors=1)\nIndexError: pop index out of range"),
    ]),
    ("`rm` on a bad index crashes. Guarding it.", [
        ("edit_file", {"file": "todo.py", "search": "        items.pop(int(args[0]))", "replace": "        n = int(args[0])\n        if not 0 <= n < len(items):\n            sys.exit(f\"no item {n}\")\n        items.pop(n)"}, "Updated todo.py"),
        ("edit_file", {"file": "test_todo.py", "search": "        self.assertEqual(store.load(), [\"b\"])", "replace": "        self.assertEqual(store.load(), [\"b\"])\n        with self.assertRaises(SystemExit):\n            run(\"rm\", \"5\")"}, "Updated test_todo.py"),
        ("bash", {"command": "py -m unittest -q"}, "! running tests", "Ran 6 tests in 0.004s\n\nOK"),
        ("bash", {"command": "git diff --stat"}, "? checking diff", " todo.py      | 7 +++++++\n test_todo.py | 9 +++++++++"),
        ("bash", {"command": "git add -A && git commit -m \"add rm command\""}, "! committing files", "[master 3f2a1c9] add rm command"),
    ]),
]


def setup(app: ex6.App):
    ctx = next(c for c in app.tui.contexts if c.name == "sol-writer")
    msgs = [ex6.Message("user", "add a `rm <n>` command to todo.py, with a test")]
    n = 0
    for text, calls in TURNS:
        tool_calls, results = [], []
        for name, args, *rest in calls:
            n += 1
            cid = f"call-{n}"
            if name == "bash":
                tool_summaries._summaries[cid] = rest[0]
            tool_calls.append({"id": cid, "name": name, "args": args})
            results.append(ex6.Message("tool", ex6.ToolResult(rest[-1]), tool_call_id=cid))
        msgs += [ex6.Message("assistant", text, tool_calls=tool_calls), *results]
    msgs.append(ex6.Message("assistant", "Added `py todo.py rm <n>`, with a bad-index guard. 6 tests pass, committed."))
    ctx.edit_messages(lambda m: m.extend(msgs))
    app.tui.current = ctx
