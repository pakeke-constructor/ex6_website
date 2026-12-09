CTX["plugin-codemode"] = [
{
"role": "file",
"name": "_ex6/codemode.py",
"text": "import functools, inspect, io, traceback\nfrom ex6 import Context, Message\nfrom _ex6.models import OPUS_LATEST\nfrom _ex6.bash import bash\nfrom _ex6.read_file import read_file\nfrom _ex6.edit_file import edit_file\n\n\ndef make_codemode(tools):\n    \"\"\"Wrap tools into one `run_python` tool. The LLM calls them as python functions.\"\"\"\n    def run_python(ctx: Context, code: str) -> str:\n        out = io.StringIO()\n        env = {t.__name__: functools.partial(t, ctx) for t in tools}\n        env[\"print\"] = functools.partial(print, file=out)\n        try:\n            exec(code, env)\n        except Exception:\n            out.write(traceback.format_exc())\n        return out.getvalue()\n\n    sigs = \"\\n\".join(f\"{t.__name__}{inspect.signature(functools.partial(t, None))}\" for t in tools)\n    run_python.__doc__ = f\"Run python code. print() to see output. Available functions:\\n{sigs}\"\n    return run_python\n\n\nSYSTEM = Message(\"system\", \"Solve tasks by writing python code.\", tools=[make_codemode([bash, read_file, edit_file])])\n\ndef setup(app):\n    app.tui.add_context(Context(app, \"codemode\", OPUS_LATEST, messages=[SYSTEM]))\n"
}
];
