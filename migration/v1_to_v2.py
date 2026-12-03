"""Rewrite a version 1 linked data enhancement in the version 2 shape.

A starting point for re-mapping existing records, not a finished tool. It
handles the core structure and passes every other property through untouched,
so domain properties that version 1 attached to a Finding stay on the Finding.

Version 2 has no Context. An empty one is dropped. One that holds anything
stops the conversion: only the vocabulary that defined those properties can
say whether they belong on a Population or a Setting.

    python migration/v1_to_v2.py in.jsonld out.jsonld
"""
import json
import sys

NS = "https://vocab.evidence-repository.org/"
TYPES = {"betweenGroups": NS + "betweenGroups", "changeOverTime": NS + "changeOverTime"}
# Version 1 named the metric with a concept; version 2 makes it the estimate's type.
METRICS = {NS + "meanDifference": "MeanDifference", NS + "cohensD": "CohensD", NS + "hedgesG": "HedgesG",
           NS + "glassDelta": "GlassDelta", NS + "oddsRatio": "OddsRatio", NS + "riskRatio": "RiskRatio",
           NS + "riskDifference": "RiskDifference", NS + "correlationR": "Correlation"}


def as_list(value):
    return value if isinstance(value, list) else [value]


def ref(node_id):
    return {"@id": node_id}


def node_id(value):
    return value if isinstance(value, str) else value["@id"]


def convert_estimate(estimate: dict) -> dict:
    out = {k: v for k, v in estimate.items() if k != "effectSizeMetric"}
    if "effectSizeMetric" in estimate:
        metric = node_id(estimate["effectSizeMetric"])
        if metric not in METRICS:
            raise ValueError(f"No version 2 class for the effect size metric {metric}")
        out["@type"] = METRICS[metric]
    return out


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

    def time_point(condition):
        """A version 1 time was a condition. It becomes one TimePoint, shared by every Observation made then."""
        return once({"@id": "_:time_" + condition["@id"].lstrip("_:"), "@type": "TimePoint",
                     "name": condition.get("name", condition["@id"])}, "time")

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
        evaluated, comparator = resolve(finding["evaluates"]), resolve(finding["comparedTo"])
        held = set(resolve(finding.get("hasContext", {}))) - {"@id", "@type"}
        if held:
            raise ValueError(
                f"The Finding's Context holds {sorted(held)}. Version 2 has no Context: who was studied is a "
                "Population and where is a Setting. Map these properties before converting.")
        over_time = {evaluated.get("@type"), comparator.get("@type")} == {"TemporalCondition"}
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
                observation["hasTimePoint"] = time_point(condition)
            observation.update({k: v for k, v in result.items() if k not in ("@id", "@type", "forCondition", "preMean", "preSd")})
            arm["hasObservation"].append(observation)
            if "preMean" in result:  # a baseline carried on the result becomes its own Observation
                baseline = {"@type": "Observation", "hasTimePoint": time_point({"@id": "_:baseline", "name": "baseline"}), "mean": result["preMean"]}
                if variable_ref: baseline["measures"] = variable_ref
                if "preSd" in result: baseline["sd"] = result["preSd"]
                if "n" in result: baseline["n"] = result["n"]
                arm["hasObservation"].append(baseline)
            by_condition[condition["@id"]] = observation["@id"]
        for condition in (evaluated, comparator):  # a comparison reported without figures for one side
            if condition["@id"] not in by_condition:
                arm = arm_for("the group" if over_time else condition["@id"], None if over_time else condition)
                sparse = {"@id": f"_:observation{next(counter)}", "@type": "Observation"}
                if variable_ref: sparse["measures"] = variable_ref
                if over_time: sparse["hasTimePoint"] = time_point(condition)
                arm["hasObservation"].append(sparse)
                by_condition[condition["@id"]] = sparse["@id"]
        new = {"@type": "Finding", "comparisonType": ref(TYPES["changeOverTime" if over_time else "betweenGroups"]),
               "compares": [ref(by_condition[evaluated["@id"]]), ref(by_condition[comparator["@id"]])],
               "comparator": ref(by_condition[comparator["@id"]])}
        if variable_ref: new["concerns"] = variable_ref
        new.update({k: v for k, v in finding.items()
                    if k not in ("@type", "evaluates", "comparedTo", "hasArmData", "hasContext", "hasOutcome")})
        if "hasEffectEstimate" in new:
            estimates = [convert_estimate(e) for e in as_list(new["hasEffectEstimate"])]
            new["hasEffectEstimate"] = estimates if len(estimates) > 1 else estimates[0]
        findings.append(new)
        if variable is not None and not any(o.get("measures") is variable for a in arms.values() for o in a["hasObservation"]):
            first = next(o for a in arms.values() for o in a["hasObservation"] if o.get("measures") == variable_ref)
            first["measures"] = variable

    out = {k: v for k, v in inv.items() if k != "hasFinding"}
    out["hasArm"] = list(arms.values())
    out["hasFinding"] = findings
    return out


if __name__ == "__main__":
    json.dump(convert(json.load(open(sys.argv[1]))), open(sys.argv[2], "w"), indent=2, ensure_ascii=False)
