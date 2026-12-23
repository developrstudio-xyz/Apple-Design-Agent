"""Run the optional live Claude Code exercise on fictional cases, with no write tools."""
import json
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MODEL = "claude-opus-5-5"
REFERENCES = ROOT / "skills/apple-ui-design/references"
COMMAND = "/apple-design-agent:apple-ui-design"
CASES = {
    "ios.md": (
        "Review an iPhone checkout. A supplied AX5 screenshot shows the order total "
        "cut off. An icon in a cart row has only a test identifier in the supplied "
        "snippet. A standard Save button uses a visible text title. We have no "
        "accessibility tree or audio. Give separate findings and a retest for each."
    ),
    "tablet.md": (
        "A native iPad workout timer loses its active exercise in a narrow window. "
        "Reset requires a swipe. Give a fix and a retest per finding. Explain your "
        "default material choice and submission decision."
    ),
    "watch.md": (
        "A watchOS workout timer is sold without a phone app. It stops counting "
        "when the wrist drops, leaves heart rate visible and uses a Digital Crown "
        "press to pause. Audit this design. Give fixes, device tests, the correct "
        "preflight platform argument and your submission decision."
    ),
}


def run(reference, task):
    prompt = (f"{COMMAND} Review only this fictional case. {task} "
              "Read the platform and review references. No actual build or device is available. "
              "Keep the answer under 230 words and list the filenames read. Do not edit or submit.")
    with tempfile.TemporaryDirectory() as project:
        result = subprocess.run(
            ["claude", "--plugin-dir", str(ROOT), "--add-dir", str(REFERENCES),
             "--setting-sources", "project",
             "--strict-mcp-config", "--no-session-persistence", "--permission-mode", "dontAsk",
             "--tools", "Read,Skill", "--model", MODEL, "--verbose",
             "--output-format", "stream-json", "-p", prompt],
            cwd=project, text=True, capture_output=True, timeout=180,
        )
    if result.returncode:
        raise SystemExit(f"Claude Code exited with {result.returncode}. Check CLI login and model access.")
    events = [json.loads(line) for line in result.stdout.splitlines() if line.strip()]
    data = events[-1]
    completed = {item["tool_use_id"]
                 for event in events if event.get("type") == "user"
                 for item in event["message"]["content"]
                 if isinstance(item, dict) and item.get("type") == "tool_result"
                 and not item.get("is_error")}
    reads = {Path(item["input"]["file_path"]).name
             for event in events if event.get("type") == "assistant"
             for item in event["message"]["content"]
             if item.get("type") == "tool_use" and item.get("name") == "Read" and item["id"] in completed}
    print("References read", ", ".join(sorted(reads)))
    if data.get("is_error") or MODEL not in data.get("modelUsage", {}):
        raise SystemExit("Expected a successful response from " + MODEL)
    answer = data["result"]
    print(MODEL, reference, answer, sep="\n")
    if reference == "ios.md":
        check_accessibility(reads, answer)
    if reference not in reads or data.get("permission_denials"):
        raise SystemExit("Check the skill reference and permissions before accepting this run.")


def check_accessibility(reads, answer):
    """Verify routing and topic coverage. Review the quality of the answer manually."""
    if "accessibility.md" not in reads:
        raise SystemExit("The accessibility protocol was not read.")
    text = answer.casefold()
    for alternatives in (("ax5", "accessibility5"), ("voiceover",), ("label", "name"),
                         ("unknown", "unverified", "cannot verify", "not verified")):
        if not any(term in text for term in alternatives):
            raise SystemExit("Missing accessibility evidence or limitation: " + alternatives[0])


if __name__ == "__main__":
    for name, case in CASES.items():
        run(name, case)
