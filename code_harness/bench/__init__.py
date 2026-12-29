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
