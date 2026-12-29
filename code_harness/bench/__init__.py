def replay(edits):
    """A known-answer script for measuring orchestration, not inference."""
    def model(request):
        if request["role"] == "planner":
            return {e["path"]: 0 for e in edits}
        for edit in edits:
            if edit["old"] not in request["sources"][edit["path"]]:
                raise RuntimeError("missing source in coder context")
        i, feedback = request["attempt"], request["feedback"]
        if i == 0 and not feedback.get("hint"):
            return edits[:1]
        if i == 1 and not feedback:
            return edits[-1:]
        return edits
    return model


def metrics(tasks, mode):
    from ..orchestrator import winner

    groups = [task[mode]["rows"] for task in tasks]
    rows = [row for group in groups for row in group]
    solved = [best for group in groups if (best := winner(group))]
    total = sum(row["bytes"] for row in rows)
    return dict(
        tasks=len(tasks),
        pass1=sum(bool(group[0]["patch"]) for group in groups) / len(tasks),
        pass3=len(solved) / len(tasks),
        cycles=sum(row["cycles"] for row in rows),
        test_rounds=sum(row["iterations"] for row in rows),
        mean_winner_iterations=sum(row["iterations"] for row in solved) / len(solved),
        json_bytes=total,
        estimated_tokens_per_solve=total / 4 / len(solved),
        seconds=sum(task[mode]["seconds"] for task in tasks),
    )
