"""Rewrite a version 1 linked data enhancement in the version 2 shape.

A starting point for re-mapping existing records, not a finished tool. It
handles the core structure and passes every other property through untouched,
so domain properties that version 1 attached to a Finding stay on the Finding.

    python migration/v1_to_v2.py in.jsonld out.jsonld
"""
import json
import sys

NS = "https://vocab.evidence-repository.org/"
TYPES = {"betweenGroups": NS + "betweenGroups", "changeOverTime": NS + "changeOverTime"}


def as_list(value):
    return value if isinstance(value, list) else [value]


def ref(node_id):
    return {"@id": node_id}


def node_id(value):
    return value if isinstance(value, str) else value["@id"]


def convert(record: dict) -> dict:
    investigations = [convert_investigation(inv) for inv in as_list(record["hasInvestigation"])]
    out = {k: v for k, v in record.items() if k != "hasInvestigation"}
    out["hasInvestigation"] = investigations if len(investigations) > 1 else investigations[0]
    return out


def convert_investigation(inv: dict) -> dict:
    nodes: dict = {}

    def index(value):
        if isinstance(value, dict):
            if "@id" in value and len(value) > 1:
                nodes[value["@id"]] = value
            for child in value.values():
                index(child)
        elif isinstance(value, list):
            for child in value:
                index(child)

    index(inv)
    resolve = lambda v: nodes[node_id(v)] if (isinstance(v, str) or list(v) == ["@id"]) else v  # noqa: E731
    v1_findings = as_list(inv.get("hasFinding", []))
    contexts = {json.dumps(resolve(f["hasContext"]), sort_keys=True) for f in v1_findings if "hasContext" in f}
    shared_context = len(contexts) == 1

    arms: dict = {}
    emitted: set = set()
    counter = iter(range(1, 10_000))

    def once(value, prefix):
        """The full node the first time, a reference after that."""
        node = resolve(value)
        node.setdefault("@id", f"_:{prefix}{next(counter)}")
        if node["@id"] in emitted:
            return ref(node["@id"])
        emitted.add(node["@id"])
        return node

    def arm_for(key, label_from=None):
        if key not in arms:
            arm = {"@id": f"_:arm{len(arms) + 1}", "@type": "Arm"}
            if label_from is not None:
                if label_from.get("@type") == "Intervention":
                    arm["hasIntervention"] = {k: v for k, v in label_from.items()}
                else:  # a control: its name and description describe the group
                    arm.update({k: v for k, v in label_from.items() if k not in ("@id", "@type")})
            arm["hasObservation"] = []
            arms[key] = arm
        return arms[key]

    findings = []
    for finding in v1_findings:
        evaluated, reference = resolve(finding["evaluates"]), resolve(finding["comparedTo"])
        over_time = {evaluated.get("@type"), reference.get("@type")} == {"TemporalCondition"}
        variable = once(finding["hasOutcome"], "variable") if "hasOutcome" in finding else None
        variable_ref = ref(variable["@id"]) if variable else None
        by_condition = {}
        for result in as_list(finding.get("hasArmData", [])):
            condition = resolve(result["forCondition"])
            # Time points were conditions in version 1; in version 2 they are one Arm observed twice.
            arm = arm_for("the group" if over_time else condition["@id"], None if over_time else condition)
            observation = {"@id": result.get("@id", f"_:observation{next(counter)}"), "@type": "Observation"}
            if variable is not None:
                observation["measures"] = variable if variable is not None and not arm["hasObservation"] and not by_condition else variable_ref
            if over_time:
                observation["hasContext"] = {"@type": "Context", "timePoint": condition.get("name", condition["@id"])}
            elif not shared_context and "hasContext" in finding:
                observation["hasContext"] = once(finding["hasContext"], "context")
            observation.update({k: v for k, v in result.items() if k not in ("@id", "@type", "forCondition", "preMean", "preSd")})
            arm["hasObservation"].append(observation)
            if "preMean" in result:  # a baseline carried on the result becomes its own Observation
                baseline = {"@type": "Observation", "hasContext": {"@type": "Context", "timePoint": "baseline"}, "mean": result["preMean"]}
                if variable_ref: baseline["measures"] = variable_ref
                if "preSd" in result: baseline["sd"] = result["preSd"]
                if "n" in result: baseline["n"] = result["n"]
                arm["hasObservation"].append(baseline)
            by_condition[condition["@id"]] = observation["@id"]
        for condition in (evaluated, reference):  # a comparison reported without figures for one side
            if condition["@id"] not in by_condition:
                arm = arm_for("the group" if over_time else condition["@id"], None if over_time else condition)
                sparse = {"@id": f"_:observation{next(counter)}", "@type": "Observation"}
                if variable_ref: sparse["measures"] = variable_ref
                if over_time: sparse["hasContext"] = {"@type": "Context", "timePoint": condition.get("name", condition["@id"])}
                arm["hasObservation"].append(sparse)
                by_condition[condition["@id"]] = sparse["@id"]
        new = {"@type": "Finding", "comparisonType": ref(TYPES["changeOverTime" if over_time else "betweenGroups"]),
               "compares": [ref(by_condition[evaluated["@id"]]), ref(by_condition[reference["@id"]])],
               "referenceObservation": ref(by_condition[reference["@id"]])}
        if variable_ref: new["concerns"] = variable_ref
        new.update({k: v for k, v in finding.items()
                    if k not in ("@type", "evaluates", "comparedTo", "hasArmData", "hasContext", "hasOutcome")})
        findings.append(new)
        if variable is not None and not any(o.get("measures") is variable for a in arms.values() for o in a["hasObservation"]):
            first = next(o for a in arms.values() for o in a["hasObservation"] if o.get("measures") == variable_ref)
            first["measures"] = variable

    out = {k: v for k, v in inv.items() if k != "hasFinding"}
    if shared_context and v1_findings:
        out["hasContext"] = resolve(v1_findings[0]["hasContext"])  # stated once, for the whole study
    out["hasArm"] = list(arms.values())
    out["hasFinding"] = findings
    return out


if __name__ == "__main__":
    json.dump(convert(json.load(open(sys.argv[1]))), open(sys.argv[2], "w"), indent=2, ensure_ascii=False)
