"""Parse a Claude Code stream-json transcript into the parts the graders need."""
import json


class Transcript:
    def __init__(self, raw_lines):
        self.events = []
        for line in raw_lines:
            line = line.strip()
            if not line:
                continue
            try:
                self.events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        self.tool_uses = []
        self.texts = []
        self.result = {}
        for ev in self.events:
            if ev.get("type") == "assistant":
                for block in ev.get("message", {}).get("content", []) or []:
                    if block.get("type") == "tool_use":
                        self.tool_uses.append({"name": block.get("name"), "input": block.get("input", {})})
                    elif block.get("type") == "text":
                        self.texts.append(block.get("text", ""))
            elif ev.get("type") == "result":
                self.result = ev

    @property
    def final_text(self):
        return self.result.get("result") or (self.texts[-1] if self.texts else "")

    @property
    def cost_usd(self):
        return self.result.get("total_cost_usd")

    @property
    def num_turns(self):
        return self.result.get("num_turns")

    @property
    def is_error(self):
        return bool(self.result.get("is_error")) or not self.result

    @property
    def permission_denials(self):
        return self.result.get("permission_denials") or []
