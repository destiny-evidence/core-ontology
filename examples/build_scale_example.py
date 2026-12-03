"""Builds scale-extension.jsonld: a hand mapping of Ozor et al. (2026),
Sustainability 18, 8996 (doi:10.3390/su18178996, CC BY) onto the version 2 core model,
using core terms only. A `_gap` in this script marks where the paper had something to say
that the core model could not hold, or could only hold by forcing it. Each is
written to the record as a Note.
"""
import json

NS = "https://vocab.evidence-repository.org/"
ref = lambda i: {"@id": i}
SCHEME = NS

def obs(i, name, outcome, ctx, loc, **kw):
    measured = any(k in kw for k in ("n", "mean", "events"))
    return {"@id": i, "@type": "Observation", "name": name, ("measures" if measured else "concerns"): ref(outcome),
            "hasTimePoint": ref(ctx), **kw, "sourceLocation": loc}

def test(kind=None, stat=None, df=None, df2=None, p=None, below=False, name=None, adjustment=None, text=None):
    t = {"@type": kind or "HypothesisTest"}
    if name: t["name"] = name
    if stat is not None: t["testStatistic"] = stat
    if df is not None: t["degreesOfFreedom"] = df
    if df2 is not None: t["denominatorDegreesOfFreedom"] = df2
    if p is not None: t["pValue"] = p
    if below: t["pValueComparator"] = ref(NS + "lessThan")
    if adjustment: t["multiplicityAdjustment"] = adjustment
    if text: t["supportingText"] = text
    return t

WILCOXON = lambda: test("WilcoxonSignedRankTest", stat=0, p=0.016)
T_ROUND = {"ng1": 37.12, "sn1": 54.80, "ng2": 30.61, "sn2": 22.55}

def est(pe, lo=None, hi=None, metric="meanDifference", loc=None, gap=None, derived=None, tests=None):
    e = {"@type": "EffectEstimate", "pointEstimate": pe}
    if lo is not None: e.update(confidenceLevel=0.95, confidenceIntervalLower=lo, confidenceIntervalUpper=hi)
    if metric: e["effectSizeMetric"] = ref(SCHEME + metric)
    e["estimateSource"] = ref(NS + "extractedFromPaper")
    if derived: e["derivedFrom"] = [ref(d) for d in derived]
    if loc: e["sourceLocation"] = loc
    if tests: e["hasHypothesisTest"] = tests
    if gap: e["_gap"] = gap
    return e

outcomes = [{"@id": "_:o_knowledge", "@type": "Outcome", "name": "Knowledge assessment score",
             "description": "Percentage of correct responses, averaged over seven co-designed knowledge areas."},
            {"@id": "_:o_women", "@type": "Variable", "name": "Women's share of attendances"}]
AREAS = [("A1", "ICT tools and emerging technologies", 26.2, 83.7), ("A7", "Gender equity, diversity and inclusion", 25.0, 82.2),
         ("A4", "Community mobilization and engagement", 27.4, 82.7), ("A6", "Climate financing", 22.6, 75.7),
         ("A3", "Agroecology and agroforestry", 29.0, 81.7), ("A5", "Research and policy advocacy", 25.1, 76.9),
         ("A2", "Smart agriculture and value addition", 30.4, 79.5)]
outcomes += [{"@id": f"_:o_{c}", "@type": "Outcome", "name": f"Knowledge: {n}"} for c, n, _, _ in AREAS]
outcomes += [{"@id": "_:o_other", "@type": "Outcome", "name": "Other reported results",
              "_gap": "Catch-all. One-off results would each need a Variable of their own to be found by topic; here they share one, so it says nothing about what any of them is."}]

SETTING = {"@id": "_:s_study", "@type": "Setting", "name": "Nigeria and Senegal",
           "_gap": "Country as a coded value needs a domain vocabulary."}
COUNTRY = {"sn": {"@id": "_:s_sn", "@type": "Setting", "name": "Senegal"},
           "ng": {"@id": "_:s_ng", "@type": "Setting", "name": "Nigeria"}}
times = [{"@id": "_:c_pre", "@type": "TimePoint", "name": "pre-training"},
         {"@id": "_:c_post", "@type": "TimePoint", "name": "post-training", "follows": ref("_:c_pre")},
         {"@id": "_:c_event", "@type": "TimePoint", "name": "at workshop"},
         {"@id": "_:c_diag", "@type": "TimePoint", "name": "diagnostic needs assessment, Jan-Aug 2024"},
         {"@id": "_:c_project", "@type": "TimePoint", "name": "during project, Aug 2025-May 2026"}]

ROUNDS = [  # id, label, description, attendances, women, pre, post, gain, lo, hi, norm
    ("ng1", "Nigeria Phase 1", "Aug 2025. 156 farmers, 91 extension agents, 60 researchers.", 307, 184, 26.4, 78.0, 51.6, 48.2, 55.0, 0.701),
    ("sn1", "Senegal Phase 1", "Podor, Oct 2025. 100 farmers, 44 extension agents, 34 researchers.", 178, 88, 23.0, 85.0, 62.0, 59.2, 64.8, 0.806),
    ("ng2", "Nigeria Phase II", "Ebonyi and Enugu, Mar 2026. 175 farmers, 113 extension agents, 84 researchers.", 372, 224, 29.0, 80.0, 51.0, 46.9, 55.0, 0.718),
    ("sn2", "Senegal Phase 2", "Podor, May 2026. 115 farmers, 46 extension agents, 24 researchers (online).", 185, 72, 27.6, 78.4, 50.8, 45.3, 56.3, 0.700)]
LABEL = {r[0]: r[1] for r in ROUNDS}
N_GAP = "n is the 7 knowledge areas (the paper's unit of analysis), not people. The arm had {} attendances. unitOfAnalysis now says so; the unit of the score (%) still has no home."

arms, findings = [], []
for i, (rid, label, desc, att, women, pre, post, gain, lo, hi, norm) in enumerate(ROUNDS):
    arm = {"@id": f"_:arm_{rid}", "@type": "Arm", "name": label, "description": desc + " Attendances, not unique individuals.", "n": att, "unitOfAnalysis": "attendance",
           "hasIntervention": ({"@id": "_:int_workshop", "@type": "Intervention", "name": "Brokered capacity-strengthening workshop",
                                "description": "Participatory workshop for farmers, extension agents and researchers on seven co-designed modules.",
                                "_gap": "One Intervention shared by four arms, although Phase 2 curricula differed. Sharing or splitting is the coder's call."}
                               if i == 0 else ref("_:int_workshop")),
           "hasObservation": [
               obs(f"_:{rid}_pre", "Pre-training score", "_:o_knowledge", "_:c_pre", "Table 3", n=7, unitOfAnalysis="knowledge area", mean=pre, _gap=N_GAP.format(att)),
               obs(f"_:{rid}_post", "Post-training score", "_:o_knowledge", "_:c_post", "Table 3", n=7, unitOfAnalysis="knowledge area", mean=post),
               obs(f"_:{rid}_women", "Women attending", "_:o_women", "_:c_event", "Table 1", n=att, unitOfAnalysis="attendance", events=women)]}
    if rid == "sn2":
        arm["hasObservation"].append(obs("_:sn2_gesi", "Reported better understanding of gender equality and social inclusion", "_:o_other", "_:c_post",
            "Section 4.3", description="97% of participants.", _gap="A bare percentage with no denominator. No core property holds it: mean and events/n both misstate it."))
    arms.append(arm)
    findings.append({"@id": f"_:gain_{rid}", "@type": "Finding", "name": f"Gain in {label}", "comparisonType": ref(NS + "changeOverTime"),
        "compares": [ref(f"_:{rid}_post"), ref(f"_:{rid}_pre")], "comparator": ref(f"_:{rid}_pre"),
        "hasEffectEstimate": [
            est(gain, lo, hi, loc="Table 3", derived=[f"_:{rid}_post", f"_:{rid}_pre"],
                tests=[test("PairedTTest", T_ROUND[rid], 6, p=0.001, below=True), WILCOXON()]),
            est(norm, metric=None, loc="Table 3", gap="Normalized (Hake) gain. Not in EffectSizeMetricScheme, and EffectEstimate has no name, so this number is unlabelled.")]})

# Results for all four rounds together are about the study as a whole, so they belong to the Investigation, not to an Arm.
study = [obs("_:all_pre", "Pre-training score, all rounds", "_:o_knowledge", "_:c_pre", "Table 3", n=28, unitOfAnalysis="knowledge area in a round", mean=26.5),
         obs("_:all_post", "Post-training score, all rounds", "_:o_knowledge", "_:c_post", "Table 3", n=28, unitOfAnalysis="knowledge area in a round", mean=80.3),
         obs("_:all_women", "Women attending, all rounds", "_:o_women", "_:c_event", "Table 1", n=1042, unitOfAnalysis="attendance", events=568)]
for c, area, pre, post in AREAS:
    study += [obs(f"_:{c}_pre", f"{c} pre-training, all rounds", f"_:o_{c}", "_:c_pre", "Table 6", n=4, unitOfAnalysis="workshop round", mean=pre),
              obs(f"_:{c}_post", f"{c} post-training, all rounds", f"_:o_{c}", "_:c_post", "Table 6", n=4, unitOfAnalysis="workshop round", mean=post)]
    findings.append({"@type": "Finding", "name": f"Gain in knowledge of {area[0].lower() + area[1:] if not area.startswith('ICT') else area}, all rounds",
                     "comparisonType": ref(NS + "changeOverTime"),
                     "compares": [ref(f"_:{c}_post"), ref(f"_:{c}_pre")], "comparator": ref(f"_:{c}_pre"),
                     "hasEffectEstimate": [est(round(post - pre, 1), loc="Table 6", derived=[f"_:{c}_post", f"_:{c}_pre"])]})
findings.append({"@type": "Finding", "name": "Gain across all rounds", "comparisonType": ref(NS + "changeOverTime"),
                 "compares": [ref("_:all_post"), ref("_:all_pre")], "comparator": ref("_:all_pre"),
                 "hasEffectEstimate": [est(53.8, 51.4, 56.3, loc="Table 3", derived=["_:all_post", "_:all_pre"],
                                           tests=[test("PairedTTest", 44.78, 27, p=0.001, below=True)])]})

for a, b, d, lo, hi, t, holm, tukey in [
        ("sn1", "ng1", 10.44, 7.26, 13.62, 8.04, 0.0012, 0.0002), ("ng2", "sn1", -11.06, -14.69, -7.42, -7.44, 0.0015, 0.0001),
        ("sn2", "sn1", -11.26, -16.18, -6.34, -5.60, 0.0055, 0.0001), ("ng2", "ng1", -0.61, -6.41, 5.18, -0.26, 1.000, 0.989),
        ("sn2", "ng1", -0.81, -6.24, 4.61, -0.37, 1.000, 0.975), ("sn2", "ng2", -0.20, -5.40, 5.00, -0.09, 1.000, 1.000)]:
    findings.append({"@type": "Finding", "name": f"Gain in {LABEL[a]} vs gain in {LABEL[b]}",
                     "comparisonType": ref(NS + "differenceInDifferences"),
                     "compares": [ref(f"_:gain_{a}"), ref(f"_:gain_{b}")],
                     "comparator": ref(f"_:gain_{b}"),
                     "hasEffectEstimate": [est(d, lo, hi, loc="Table 5", tests=[
                         test("PairedTTest", t, 6, p=holm, adjustment="Holm"),
                         test(name="Tukey HSD", df=18, p=tukey, adjustment="Tukey HSD")])]})
all8 = [ref(f"_:gain_{r[0]}") for r in ROUNDS]
findings.append({"@type": "Finding", "name": "Difference in gain between the four rounds", "compares": all8,
    "hasHypothesisTest": [test("Anova", 15.63, 3, 18, p=0.001, below=True)],
    "hasEffectEstimate": [est(0.72, metric=None, loc="Table 4",
    gap="Partial eta-squared for the round effect. The metric is not in EffectSizeMetricScheme, so the number is unlabelled.")],
    "sourceLocation": "Table 4"})
for label, d, lo, hi, f, pv, below in [("country (Senegal - Nigeria)", 5.12, 2.21, 8.03, 13.70, 0.0016, False),
                                       ("phase (Phase 2 - Phase 1)", -5.94, -8.84, -3.03, 18.40, 0.001, True),
                                       ("country x phase interaction", -5.32, -8.23, -2.41, 14.79, 0.0012, False)]:
    findings.append({"@type": "Finding", "name": f"Contrast: {label}", "compares": all8,
        "hasEffectEstimate": [est(d, lo, hi, loc="Section 4.3.1", tests=[test("Anova", f, 1, 18, p=pv, below=below)])],
        "_gap": "A contrast between groups of arms. No comparison type covers it, so the name is the only thing that says which arms are set against which."})

arms.append({"@id": "_:arm_sn_diag", "@type": "Arm", "name": "Senegal diagnostic sample",
    "description": "Podor needs assessment: key informant interviews with farmers, extension agents and researchers.",
    "hasObservation": [
        obs("_:sn_fin_unaware", "Extension agents unaware of climate finance opportunities", "_:o_other", "_:c_diag", "Section 4.2", hasPopulation=ref("_:p_sn_agents"), description="92%"),
        obs("_:sn_fin_access", "Extension agents with access to financial resources for adaptation", "_:o_other", "_:c_diag", "Section 4.2", hasPopulation=ref("_:p_sn_agents"), description="16.67%"),
        obs("_:sn_women_agents", "Women among surveyed extension agents", "_:o_other", "_:c_diag", "Section 4.2", hasPopulation=ref("_:p_sn_agents"), description="8.33%"),
        obs("_:sn_heard", "Farmers reporting that advisers listen to them", "_:o_other", "_:c_diag", "Section 4.6", hasPopulation=ref("_:p_sn_farmers"), description="70%")]})
POPULATIONS = [{"@id": "_:p_sn_agents", "@type": "Population", "name": "Extension agents, Senegal diagnostic sample"},
               {"@id": "_:p_sn_farmers", "@type": "Population", "name": "Farmers, Senegal diagnostic sample"},
               {"@id": "_:p_ng_farmers", "@type": "Population", "name": "Farmers, Nigeria diagnostic sample"}]
by_id = lambda i: next(a for a in arms if a["@id"] == i)  # noqa: E731
outcomes.append({"@id": "_:o_heard", "@type": "Outcome", "name": "Farmer reports being listened to by advisers"})
SPARSE = ("Sparse Observation: the paper says this group was measured but reports no figures for it. "
          "It records what was compared so the Finding has something to refer to.")
for sex in ("women", "men"):
    by_id("_:arm_sn_diag")["hasObservation"].append(
        {"@id": f"_:sn_heard_{sex}", "@type": "Observation", "measures": ref("_:o_heard"), "hasTimePoint": ref("_:c_diag"),
         "hasPopulation": {"@type": "Population", "name": f"{sex.capitalize()} farmers, Senegal diagnostic sample",
                           "subPopulationOf": ref("_:p_sn_farmers")},
         "sourceLocation": "Section 4.6", "_comment": SPARSE})
findings.append({"@type": "Finding", "compares": [ref("_:sn_heard_women"), ref("_:sn_heard_men")],
    "comparisonType": ref(NS + "betweenGroups"),
    "description": "Whether a farmer reported being listened to by advisers differed significantly by gender. The direction is not reported.",
    "supportingText": "a dependency test found that gender significantly influenced whether a farmer was heard",
    "sourceLocation": "Section 4.6",
    "hasHypothesisTest": [test(name="Dependency test")],
    "_gap": "The paper names no test and gives no statistic or p-value, so the HypothesisTest holds only a name: numbers are never inferred from prose."})
arms.append({"@id": "_:arm_ng_diag", "@type": "Arm", "name": "Nigeria diagnostic sample", "description": "Enugu and Ebonyi needs assessment and validation workshops.",
    "hasObservation": [
        obs("_:ng_fin_barrier", "Farmers citing poor awareness of climate finance as primary barrier", "_:o_other", "_:c_diag", "Section 4.2", hasPopulation=ref("_:p_ng_farmers"), description="65.1%")]})
outcomes.append({"@id": "_:o_priorities", "@type": "Outcome", "name": "Training priorities"})
for sex, text in (("women", "Financial literacy and organic, chemical-free pest and disease management to reduce input costs."),
                  ("men", "Advanced agro-technologies such as push-pull systems, and ICT tools for real-time weather forecasts.")):
    by_id("_:arm_ng_diag")["hasObservation"].append(
        obs(f"_:ng_prio_{sex}", "Training priorities", "_:o_priorities", "_:c_diag", "Section 4.2", description=text,
            hasPopulation={"@type": "Population", "name": f"{sex.capitalize()} farmers, Nigeria diagnostic sample",
                           "subPopulationOf": ref("_:p_ng_farmers")}))
findings.append({"@type": "Finding", "compares": [ref("_:ng_prio_women"), ref("_:ng_prio_men")],
    "comparisonType": ref(NS + "betweenGroups"),
    "description": "Female farmers prioritised financial literacy and low-input pest management; male farmers prioritised advanced agro-technologies and ICT tools.",
    "sourceLocation": "Section 4.2"})
# Results in Nigeria that are about no one round: an agreement with a ministry is not a measurement on a group of units.
study += [
    obs("_:ng_bottles", "Upcycled-bottle crop protection, Nwanyi Bu Ihe cooperative, Nsukka", "_:o_other", "_:c_project", "Section 4.3.2", hasSetting=ref("_:s_ng"),
        description="Deployed on 15 farms with 2000 devices; 100% crop protection reported; spontaneous adoption by neighbouring non-participants."),
    obs("_:ng_digital", "Participants trained on and adopting digital agricultural tools", "_:o_other", "_:c_project", "Section 4.3.2", hasSetting=ref("_:s_ng"), n=207,
        _gap="207 participants in Nigeria, drawn from both Nigeria rounds to an unknown degree. Nothing says which Arms a study-level result draws on."),
    obs("_:ng_mou", "Five-year MoU with Enugu State Ministry of Agriculture", "_:o_other", "_:c_project", "Section 4.5", hasSetting=ref("_:s_ng"),
        description="Institutionalizes the project's locally led adaptation strategies and sets up a Joint Technical Working Group.")]

# Each round and each diagnostic sample was in one country, so its Arm says so. The study's Setting covers both.
seen = set()
for arm in arms:
    country = arm["@id"][len("_:arm_"):][:2]
    if country in COUNTRY:
        arm["hasSetting"] = ref(COUNTRY[country]["@id"]) if country in seen else COUNTRY[country]
        seen.add(country)

def with_notes(node):
    """Turn each `_gap` into a Note on the node it was written on."""
    if isinstance(node, dict):
        gap = node.pop("_gap", None)
        if gap:
            node["hasNote"] = {"@type": "Note", "description": gap}
        for value in node.values():
            with_notes(value)
    elif isinstance(node, list):
        for value in node:
            with_notes(value)
    return node


doc = {"@context": {"@vocab": NS, "_comment": None, "_outcomes": "@nest"},
       "_comment": "Hand mapping of Ozor et al. (2026), Sustainability 18, 8996, doi:10.3390/su18178996, onto the version 2 core model, core terms only. Notes mark where the model could not hold what the paper reports.",
       "@type": "LinkedDataEnhancement",
       "hasInvestigation": {"@type": "Investigation", "n": 1042, "unitOfAnalysis": "attendance",
           "hasPopulation": {"@type": "Population", "name": "Farmers, extension agents and researchers",
                             "description": "Attending capacity-strengthening workshops.",
                             "_gap": "Described in words. Participant type as a coded value needs a domain vocabulary. The Arms state no Population of their own: each round's mix of participants is still in its description."},
           "hasSetting": SETTING, "hasArm": arms, "hasObservation": study, "hasFinding": findings},
       "@included": outcomes + times + POPULATIONS}
from pathlib import Path
json.dump(with_notes(doc), open(Path(__file__).parent / "scale-extension.jsonld", "w"), indent=2, ensure_ascii=False)
