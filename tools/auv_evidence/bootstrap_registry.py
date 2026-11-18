"""One-time seed extraction; refuses to overwrite the frozen registry."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main():
    text = (ROOT / "AUV-EVID-S0S6_PLAN.md").read_text()
    experiments = []
    for match in re.finditer(r"^#### (AE-S\d-\d\d)｜([^\n]+)\n(.*?)(?=^#### |^## |\Z)", text, re.M | re.S):
        eid, title, card = match.groups()
        assets = [{"id": a, "title": t.strip(), "kind": a[-3]}
                  for a, t in re.findall(r"\| `(AE-S\d-\d\d-[FTPV]\d\d)` \| ([^|]+) \|", card)]
        def field(label):
            found = re.search(r"\*\*" + label + r"[：:]\*\* ([^\n]+)", card)
            return found.group(1) if found else None
        experiments.append({"id": eid, "stage": eid[3:5], "title": title,
                            "priority": re.search(r"优先级：(P\d)", card).group(1),
                            "question": field("要回答的问题"),
                            "input_contract": field("原始记录与实际映射"),
                            "metric_plan": field("指标/统计计划"),
                            "hardware_preconditions": field("硬件接入前提"),
                            "claim_boundary": field("结论边界"), "assets": assets,
                            "legacy_alias": [], "threshold_status": "UNSET"})
    assert len(experiments) == 31
    path = ROOT / "configs/auv_evidence/registry.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump({"project_id": "AUV-EVID-S0S6", "schema_version": 1,
                   "experiments": experiments}, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
