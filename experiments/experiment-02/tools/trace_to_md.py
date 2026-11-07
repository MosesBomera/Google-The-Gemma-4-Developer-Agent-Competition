"""Render each task's agent trace as a readable Markdown file, one step per section.

A results folder is what a run-<arm>.ipynb notebook writes for an agent run: runs.jsonl, traces/,
llm_calls/ and compactions/. For each task in runs.jsonl this writes OUT_DIR/<task>.md with:

  - a header: outcome, stop reason, call counts and timings from trace_metrics.py;
  - the task prompt, folded;
  - every step in order: the model's thought, the tool call's arguments and the tool's result,
    with context compactions placed where they happened;
  - the grader's failing tests, its full output (folded) and the submitted patch.

Call numbers follow trace_metrics.py: get_status, submit_patch and calls refused after a budget
ran out are not counted, and the installer's call is call 1.

Usage: python3 trace_to_md.py RESULTS_DIR OUT_DIR [--title PREFIX]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify_call_failures import FREE_TOOLS, classify_results, is_budget_refusal, parse_observation  # noqa: E402
from trace_metrics import read_jsonl, task_metrics  # noqa: E402

LANG = {".py": "python", ".toml": "toml", ".cfg": "ini", ".ini": "ini", ".md": "markdown",
        ".yaml": "yaml", ".yml": "yaml", ".json": "json", ".txt": "text", ".rst": "rst"}
RESULT_TEXT_FIELDS = ("stdout", "stderr", "content", "diff", "error_message", "error", "_text")


def fence(text: str, lang: str = "") -> str:
    """A fenced block that survives backticks inside the text."""
    longest = max((len(m) for m in re.findall(r"`+", text)), default=0)
    ticks = "`" * max(3, longest + 1)
    return f"{ticks}{lang}\n{text.rstrip(chr(10))}\n{ticks}"


def quote(text: str) -> str:
    return "\n".join("> " + line if line else ">" for line in text.strip().splitlines())


def lang_for(path: str) -> str:
    return LANG.get(Path(path).suffix, "")


def render_args(tool: str, args) -> str:
    if not isinstance(args, dict):
        return fence(json.dumps(args, indent=2, ensure_ascii=False), "json")
    if not args:
        return "_No arguments._"
    if tool == "run_command" and set(args) == {"command"}:
        return fence(str(args["command"]), "bash")
    lang = lang_for(str(args.get("filepath") or args.get("file_path") or ""))
    out = []
    for key, value in args.items():
        if isinstance(value, str) and "\n" in value:
            out.append(f"`{key}`:\n\n{fence(value, lang)}")
        else:
            out.append(f"`{key}`: `{json.dumps(value, ensure_ascii=False)}`")
    return "\n\n".join(out)


def render_result(tool: str, obs: dict) -> str:
    details = obs.get("details") if isinstance(obs.get("details"), dict) else {}
    head = [f"**{obs[k]}**" if k == "status" else f"`{k}`: {obs[k]}"
            for k in ("status", "error_type", "exit_code") if k in obs]
    if "exit_code" not in obs and "exit_code" in details:
        head.append(f"`exit_code`: {details['exit_code']}")
    extras = {k: v for k, v in obs.items()
              if k not in RESULT_TEXT_FIELDS + ("status", "error_type", "exit_code",
                                                "budget_warning", "details")}
    head += [f"`{k}`: {json.dumps(v, ensure_ascii=False)}" for k, v in extras.items()]
    out = [" · ".join(head)] if head else []
    lang = lang_for(str(obs.get("filepath", "")))
    for key in RESULT_TEXT_FIELDS:
        value = obs.get(key)
        if value in (None, ""):
            continue
        text = value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False)
        kind = "diff" if key == "diff" else (lang if key == "content" else "text")
        out.append(f"{key}:\n\n{fence(text, kind)}")
    shown = str(obs.get("error_message", ""))
    for key in ("stdout", "stderr"):  # a failed command's output, unless error_message already holds it
        value = str(details.get(key) or "")
        if value.strip() and value.strip() not in shown:
            out.append(f"{key}:\n\n{fence(value, 'text')}")
    if obs.get("budget_warning"):
        out.append(f"> ⚠️ Budget: {obs['budget_warning']}")
    return "\n\n".join(out) if out else "_Empty result._"


def short_summary(test_output: str) -> str:
    start = test_output.find("short test summary info")
    if start < 0:
        return ""
    block = test_output[start:].splitlines()[1:]
    return "\n".join(line for line in block if line.startswith(("FAILED", "ERROR")) or " failed" in line
                     or " passed" in line)


def render_task(results_dir: Path, run: dict, metrics: dict, title: str) -> str:
    task = run["id"]
    steps = json.loads((results_dir / "traces" / f"trace_{task}.json").read_text()).get("steps", [])
    compactions = read_jsonl(results_dir / "compactions" / f"{task}.jsonl")
    result = run.get("result") if isinstance(run.get("result"), dict) else {}
    t0 = next((s.get("extra", {}).get("timestamp") for s in steps if s.get("extra", {}).get("timestamp")), None)

    lines = [f"# {title}{task}", ""]
    rows = [
        ("Repository", run.get("repo", "")),
        ("Resolved", "**yes**" if run.get("resolved") else "**no**"),
        ("Stop reason", metrics.get("stop_reason", "")),
        ("Counted tool calls", metrics.get("tool_calls", "")),
        ("First source edit (call #)", metrics.get("first_edit_call", "") or "none"),
        ("Malformed calls", metrics.get("malformed_calls", "")),
        ("Compactions", metrics.get("compactions", "")),
        ("Agent seconds", metrics.get("agent_seconds", "")),
        ("Hidden-test exit code", run.get("test_exit_code", "")),
    ]
    lines += ["| | |", "| :--- | :--- |"] + [f"| {k} | {v} |" for k, v in rows] + [""]

    pending = sorted(compactions, key=lambda c: c.get("t", 0))
    counted = 0
    step_no = 0
    for step in steps:
        extra = step.get("extra") or {}
        ts = extra.get("timestamp")
        while pending and ts is not None and pending[0].get("t", 0) <= ts:
            lines += render_compaction(pending.pop(0), t0)
        when = f"+{ts - t0:.1f} s" if ts is not None and t0 is not None else ""
        author = extra.get("author", step.get("source", ""))
        message = (step.get("message") or "").strip()

        if step.get("source") == "user":
            lines += ["## Task prompt", "", "<details><summary>Show the full prompt</summary>", "",
                      fence(message, "text"), "", "</details>", "", "## Steps", ""]
            continue

        calls = step.get("tool_calls") or []
        usage = step.get("metrics") or {}
        tokens = (f"{usage.get('prompt_tokens', 0):,} in / {usage.get('completion_tokens', 0):,} out"
                  if usage else "")
        if not calls:
            step_no += 1
            label = "Final reply" if extra.get("event_type") == "final" else "Text reply"
            lines += [f"### {step_no}. {label} · {author}", "",
                      f"_{' · '.join(x for x in (when, tokens) if x)}_", "",
                      quote(message) if message else "_(empty)_", ""]
            continue

        obs = parse_observation(step)
        for call in calls:
            step_no += 1
            tool = call.get("function_name", "")
            if is_budget_refusal(obs):
                tag = "refused, budget spent"
            elif tool in FREE_TOOLS:
                tag = "free"
            else:
                counted += 1
                tag = f"call {counted}"
            lines += [f"### {step_no}. `{tool}` · {tag} · {author}", "",
                      f"_{' · '.join(x for x in (when, tokens) if x)}_", ""]
            if message:
                lines += ["**Thought**", "", quote(message), ""]
            lines += ["**Call**", "", render_args(tool, call.get("arguments")), "",
                      "**Result**", "", render_result(tool, obs), ""]
    for compaction in pending:
        lines += render_compaction(compaction, t0)

    lines += ["## Grader", ""]
    output = result.get("test_output") or ""
    summary = short_summary(output)
    lines += [f"Resolved: **{'yes' if run.get('resolved') else 'no'}**, exit code "
              f"{run.get('test_exit_code', '')}.", ""]
    if summary:
        lines += [fence(summary, "text"), ""]
    if output:
        lines += ["<details><summary>Full test output</summary>", "", fence(output, "text"), "",
                  "</details>", ""]
    lines += ["## Submitted patch", "", fence(run.get("patch") or "(empty)", "diff"), ""]
    return "\n".join(lines)


def render_compaction(c: dict, t0) -> list[str]:
    when = f"+{c['t'] - t0:.1f} s · " if t0 is not None and c.get("t") else ""
    head = (f"> 🗜️ **Context compacted** · {when}{c.get('n_events', '?')} events summarised, "
            f"{c.get('prompt_tokens', '?')} prompt tokens → {c.get('summary_tokens', '?')} summary tokens")
    out = [head, ""]
    if c.get("summary"):
        out += ["<details><summary>Summary the model saw from here on</summary>", "",
                fence(c["summary"], "text"), "", "</details>", ""]
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("results_dir", type=Path)
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--title", default="", help="prefix for each file's heading")
    args = parser.parse_args(argv)

    runs = read_jsonl(args.results_dir / "runs.jsonl")
    failures = classify_results(args.results_dir)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    index = [f"# {args.title.rstrip(' :·-') or 'Traces'}", "",
             "| Task | Resolved | Stop | Calls | First edit | Agent s |",
             "| :--- | :--- | :--- | ---: | ---: | ---: |"]
    for run in runs:
        metrics = task_metrics(args.results_dir, run, failures)
        path = args.out_dir / f"{run['id']}.md"
        path.write_text(render_task(args.results_dir, run, metrics, args.title))
        index.append(f"| [{run['id']}]({path.name}) | {'yes' if run.get('resolved') else 'no'} | "
                     f"{metrics.get('stop_reason', '')} | {metrics.get('tool_calls', '')} | "
                     f"{metrics.get('first_edit_call', '') or '—'} | {metrics.get('agent_seconds', '')} |")
        print(f"wrote {path}")
    (args.out_dir / "README.md").write_text("\n".join(index) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
