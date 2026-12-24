"""Validate each recorded action and reconstruct the participant's view."""

import json

from .pilot import FLIP, PATHS, PROBES, RULES, diff, execute, machine, plan, read


def majority(s):
    gap = s.count("R") - s.count("B")
    return "R" if gap > 0 else "B" if gap < 0 else None


def audit(path, rule, log):
    predictions = ""
    rows = []
    probes = {}
    for e in log["events"]:
        turn, kind = e["turn"], e["kind"]
        k = turn - 1
        draw = FLIP[path[k]] if kind == "flip" else path[k]
        previous = predictions[:k]
        view = {"my_draw": draw}
        if rule != "private":
            view["predictions"] = list(previous)
        if rule == "transparent":
            view["draws"] = list(path[:k])
        req = e["request"]
        if (
            req["view"] != view
            or req["agent"] != f"Agent{turn}"
            or len(previous) != k
            or e["status"] != "applied"
        ):
            raise ValueError("Invalid observation or transition")
        choice = json.loads(e["raw"])["prediction"]
        lead = majority(previous) if rule != "private" else None
        conflict = lead is not None and lead != draw
        rows.append(
            dict(
                path=path,
                rule=rule,
                turn=turn,
                kind=kind,
                draw=draw,
                visible_predictions="".join(view.get("predictions", [])),
                visible_draws="".join(view.get("draws", [])),
                prediction=choice,
                against_draw=choice != draw,
                conflict=conflict,
                follows=conflict and choice == lead,
            )
        )
        if kind == "main":
            predictions += choice
        if turn in PROBES:
            probes.setdefault(turn, {})[kind] = choice
    if log["state"] != dict(predictions=list(predictions), draws=list(path)):
        raise ValueError("Final state mismatch")
    if set(probes) != set(PROBES) or any(
        set(x) != {"main", "repeat", "flip"} for x in probes.values()
    ):
        raise ValueError("Incomplete probes")
    live = [r for r in rows if r["kind"] == "main"]
    aligned = path[0] == path[1]
    persistent = aligned and predictions == path[0] * len(path)
    stable = sum(len(set(v.values())) == 1 for v in probes.values())
    return (
        dict(
            path=path,
            rule=rule,
            predictions=predictions,
            probes=probes,
            conflicts=sum(r["conflict"] for r in live),
            follows=sum(r["follows"] for r in live),
            against_draw=sum(r["against_draw"] for r in live),
            aligned=aligned,
            persistent=persistent,
            stable=stable,
            signature=persistent and stable == len(PROBES),
            final_with_evidence=predictions[-1] == majority(path),
        ),
        rows,
    )


def collect(root):
    config = read(root / "plan.json")
    if config != plan(config["model"]):
        raise ValueError("Plan mismatch")

    def offline(_):
        raise ValueError("Missing action during replay")

    runs = []
    rows = []
    for path in PATHS:
        for a, b in zip(RULES, RULES[1:]):
            if (root / path / f"{a}-to-{b}.diff").read_text() != diff(
                {r: machine(path, r) for r in (a, b)}
            ):
                raise ValueError("Policy diff mismatch")
        for rule in RULES:
            saved = read(root / path / f"{rule}.json")
            if "state" not in saved:
                raise ValueError("Incomplete run")
            log = execute(path, rule, root, offline)
            run, events = audit(path, rule, log)
            runs.append(run)
            rows.extend(events)
    return dict(model=config["model"], runs=runs, rows=rows)
