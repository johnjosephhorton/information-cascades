"""Score fixed rules on recorded views. No rule observes a hidden past draw."""

from collections import Counter

from .pilot import RULES


def balance(colors):
    return colors.count("R") - colors.count("B")


def predict(view, method, *, signal_bits=1):
    """Equal priors, 2:1 signals, deterministic tie break toward the private signal."""
    if method not in ("bayes", "votes"):
        raise ValueError(method)
    history = view.get("predictions", "")
    if "draws" in view:
        # With all signals visible, guesses add no independent evidence.
        public = balance(view["draws"])
    elif method == "votes":
        public = balance(history)
    else:
        public = 0
        for guess in history:
            # Up to a two-unit lead, each guess reveals its private draw.
            # Thereafter either draw produces the same action, so odds freeze.
            if abs(public) < 2:
                public += balance(guess)
            elif guess != ("R" if public > 0 else "B"):
                raise ValueError("History impossible under the Bayesian benchmark")
    signal = view["my_draw"]
    # The proposed final-agent diagnostic varies only this signal's weight.
    score = public + signal_bits * balance(signal)
    return "R" if score > 0 else "B" if score < 0 else signal


def benchmark(record):
    rows = []
    for row in record["rows"]:
        view = {"my_draw": row["draw"]}
        if row["rule"] != "private":
            view["predictions"] = row["visible_predictions"]
        if row["rule"] == "transparent":
            view["draws"] = row["visible_draws"]
        rows.append(
            {
                **{k: row[k] for k in ("path", "rule", "turn", "kind")},
                "observed": row["prediction"],
                "bayes": predict(view, "bayes"),
                "votes": predict(view, "votes"),
            }
        )

    def score(group):
        return {
            "decisions": len(group),
            "bayes_matches": sum(r["bayes"] == r["observed"] for r in group),
            "votes_matches": sum(r["votes"] == r["observed"] for r in group),
            "disagreements": sum(r["votes"] != r["bayes"] for r in group),
        }

    return {
        "parent": "001_baseline",
        "analysis": "post_hoc",
        "by_kind": {
            k: score([r for r in rows if r["kind"] == k])
            for k in ("main", "repeat", "flip")
        },
        "by_rule": {k: score([r for r in rows if r["rule"] == k]) for k in RULES},
        "rows": rows,
    }


def compare(left, right):
    """Require complete one-to-one matches on experimental assignments."""

    def index(record):
        keys = ("path", "rule", "turn", "kind")
        items = {tuple(r[k] for k in keys): r for r in record["rows"]}
        if not items or len(items) != len(record["rows"]):
            raise ValueError("Empty or duplicate decision keys")
        return items

    a, b = index(left), index(right)
    if a.keys() != b.keys():
        raise ValueError("Unmatched decision keys")
    counts = {k: Counter() for k in ("main", "repeat", "flip")}
    for key, row in a.items():
        other = b[key]
        if row["draw"] != other["draw"]:
            raise ValueError(f"Unmatched draw at {key}")
        group = counts[row["kind"]]
        group["matched"] += 1
        group["changed_prediction"] += row["prediction"] != other["prediction"]
        group["different_history"] += (
            row["visible_predictions"] != other["visible_predictions"]
        )
    return dict(left=left["model"], right=right["model"], by_kind=counts)
