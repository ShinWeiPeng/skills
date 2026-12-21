# Algorithm inventory

| Product feature | Owner module | Screening | Record |
|---|---|---|---|
| Flow cost review and model assurance | `governance_workflow_domain` | Triggered: observable candidate filtering, tiered evidence escalation, assurance verdicts, and Pareto recommendation behavior | [ALG-0005](ALG-0005-evidence-calibrated-flow-cost-review.md) |
| Compatible Python runtime selection | `python_runtime_selection_domain` | Triggered: ordered search, minimum-version threshold, fallback, and fail-closed behavior determine whether local installation proceeds | [ALG-0006](ALG-0006-compatible-python-runtime-selection.md) |
| Guided workflow composition | `guided_workflow_router` | Not applicable: a fixed table maps each request kind to one skill, with no ranking or heuristic choice | No record |
| SPEC structure check | `spec_governance_domain` | Not applicable: a fixed list of required sections and ID rules with one prescribed result | No record |
| Plugin artifact assembly | `plugin_assembly_composition` | Not applicable beyond ALG-0006 runtime admission: deterministic file selection and SHA-256 identity, with no ranking, tuning, or heuristic choice | No record |
| Personal Marketplace publication-tree generation | `plugin_assembly_composition` | Not applicable: exact path mapping and byte-for-byte release identity checks have one prescribed result with no heuristic, statistical, scheduling, or optimization choice | No record |
| Local Codex runtime resolution | `local_install_adapter` | Not applicable: this integration adapter probes two contractually ordered executable locations and applies a fixed availability fallback; it owns no product-domain ranking, tuning, estimation, optimization, or probabilistic method | No record |
| Codex plugin discovery | `codex_plugin_adapter` | Not applicable: declarative manifest ingestion | No record |
