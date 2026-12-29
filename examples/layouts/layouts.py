"""Original explanatory views of four published algorithms. See index.html for scope."""

from diagram import B, Figure, L, R, T


def hybridflow():
    """Algorithm 1. One frontier state above, the executor and resource update below."""
    d = Figure("hybridflow", "HybridFlow · Scheduler and executor", "routing", "overview-detail", 263)
    d.header("a", "Dependency-aware scheduling", 4, 2, 496)

    d.group("input", (4, 38, 34, 44))
    d.icon("question", "query", 10, 40, 22, "sky", "input")
    d.text("input-label", (4, 64, 34, 14), "Query", "label", parent="input")
    d.module("planner", (51, 43, 54, 34), "mint", "Planner", "SLM")
    d.shape("tasks", (120, 25, 111, 70), "lilac")
    d.text("tasks-title", (120, 27, 111, 12), "Validated task DAG", "label", True, "tasks")
    d.network(
        "tasks",
        {
            "1": (132, 64, "mint"),
            "2": (160, 49, "sky"),
            "3": (160, 79, "sky"),
            "4": (190, 49, None),
            "5": (190, 79, None),
            "6": (219, 64, None),
        },
        ["12", "13", "24", "25", "35", "46", "56"],
    )
    d.shape("queue", (246, 34, 68, 52), "sky")
    d.text("queue-title", (246, 36, 68, 13), "Ready queue", "label", True, "queue")
    for i, x in enumerate((269, 291), 2):
        d.badge("ready-" + str(i), x, 59, str(i), "sky", "queue", 15, white=True)
    d.text("frontier", (246, 70, 68, 12), "After task 1", parent="queue")
    d.module("run", (333, 42, 70, 36), "honey", "Route & run", "One task (b)")
    d.module("aggregate", (427, 43, 73, 34), "mint", "Aggregate", "In DAG order")
    d.text("done", (402, 45, 26, 12), "Done", ink=d.mid)
    for a, b in [
        ("input", "planner"),
        ("planner", "tasks"),
        ("tasks", "queue"),
        ("queue", "run"),
        ("run", "aggregate"),
    ]:
        d.arrow(a, b)
    d.arrow("run", "queue", B, B, via=[(368, 104), (280, 104)], dash=True)
    d.text("unblock", (284, 90, 80, 12), "New ready tasks", ink=d.mid)

    d.header("b", "Budget-adaptive execution of one ready task", 4, 115, 496)
    # The two inputs to utility are distinct. Current use also sets the threshold.
    d.module("task", (4, 146, 61, 32), "sky", "Ready task", "Subtask text")
    d.module("embedding", (82, 146, 68, 32), "lilac", "Embed", "Task vector")
    d.module("utility", (168, 146, 68, 32), "honey", "Predict", "Cloud utility")
    d.module("usage", (4, 201, 61, 32), "mint", "API cost", "Elapsed time")
    d.module("budget", (82, 201, 68, 32), "mint", "Track usage", "Current state")
    d.module("threshold", (168, 201, 68, 32), "honey", "Adapt", "Threshold")
    for a, b in [
        ("task", "embedding"),
        ("embedding", "utility"),
        ("usage", "budget"),
        ("budget", "threshold"),
    ]:
        d.arrow(a, b)
    d.arrow("budget", "utility", T, B, via=[(116, 189.5), (202, 189.5)])
    d.shape(
        "decision", (249, 149.5, 78, 80), "honey", "Utility >\nthreshold?", shape="diamond", bold=True
    )
    # The four ports sit on the sloping sides, aligned with the two data rows.
    for source, target, dy in [("utility", "cloud", 0.15625), ("threshold", "edge", 0.84375)]:
        offset = min(dy, 1 - dy)
        d.arrow(source, "decision", R, (0.5 - offset, dy))
        d.arrow("decision", target, (0.5 + offset, dy), L)
    d.module("cloud", (354, 146, 77, 32), "sky", "Cloud", "LLM", "cloud")
    d.module("edge", (354, 201, 77, 32), "coral", "Edge", "SLM", "edge")
    d.text("yes", (328, 146, 25, 12), "Yes", bold=True)
    d.text("no", (328, 202, 25, 12), "No", bold=True)
    d.module("record", (447, 170.5, 45, 38), "lilac", "Record", "Result")
    d.arrow("cloud", "record", R, T, via=[(469.5, 162)])
    d.arrow("edge", "record", R, B, via=[(469.5, 217)])
    d.arrow("record", "usage", R, B, via=[(501, 189.5), (501, 251), (34.5, 251)], dash=True)
    d.text(
        "update",
        (82, 237, 302, 12),
        "Update elapsed time and API cost before the next decision",
        ink=d.mid,
    )
    return d


def bandmas():
    """Section IV and Algorithm 1. Illustrative three-packet replay and adaptive admission."""
    d = Figure("bandmas", "BANDMAS · Training and admission", "exchange", "offline-online", 245)
    d.header("a", "Online packet ranking", 4, 2, 277)
    d.header("b", "Offline replay", 4, 123, 157)
    d.header("c", "Adaptive admission", 301, 2, 199)
    d.group("source", (4, 43, 46, 48))
    d.icon("sender", "message", 14, 44, 26, "mint", "source")
    d.text("message", (4, 73, 46, 14), "Message", "label", parent="source")
    d.shape("types", (63, 25, 105, 84), "mint")
    d.text("typed-title", (63, 28, 105, 12), "Typed packets", "label", True, "types")
    for i, (kind, hue) in enumerate(
        zip(("Claim", "Evidence", "Uncertainty", "Request"), ("sky", "mint", "lilac", "honey"))
    ):
        y = 43 + 15.6 * i
        key = f"field-{i}"
        d.shape(key, (71, y, 89, 12.5), hue, white=True, parent="types")
        d.rule(key + "-stripe", (76, y + 2.1, 2.2, 8.3), d.roles[hue]["color"], key)
        d.text(key + "-name", (82, y, 75, 12.5), kind, parent=key, align="left")
    d.module("scorer", (185, 46, 96, 42), "lilac", "Frozen predictor", "Rank by packet value")
    d.arrow("source", "types")
    d.arrow("types", "scorer")
    # Two replay contrasts for p. Symbol positions stand for packet identities, never quantities.
    for name, title, y, left, right in (
        ("suff", "Sufficiency", 151, "p", ""),
        ("nec", "Necessity", 199, "pqr", "qr"),
    ):
        d.shape(name, (4, y, 154, 39), "sky")
        d.text(name + "-name", (8, y + 1, 146, 12), title, "small", True, name)
        for j, tokens in enumerate((left, right)):
            cx = 43 + j * 77
            if not tokens:
                d.text("empty", (cx - 27, y + 15, 54, 19), "No packets", parent=name)
            for k, s in enumerate(tokens):
                dx = cx + (k - (len(tokens) - 1) / 2) * 18
                d.shape(
                    name + f"-{j}-" + s,
                    (dx - 7.6, y + 16, 15.2, 15.2),
                    "coral" if s == "p" else None,
                    s,
                    name,
                    white=(s != "p"),
                    bold=(s == "p"),
                    italic=True,
                )
        d.text(name + "-versus", (70, y + 16, 22, 15.2), "vs.", parent=name, ink=d.mid)
    d.module("effect", (185, 173, 96, 43), "honey", "Mean utility change", "Replay effect for p")
    d.arrow("suff", "effect", R, (0, 0.25), via=[(171, 170.5), (171, 183.75)])
    d.arrow("nec", "effect", R, (0, 0.75), via=[(171, 218.5), (171, 205.25)])
    d.arrow("effect", "scorer", T, B, dash=True, hue="lilac")
    d.text("fit", (238, 108, 48, 35), "Fit once,\nthen freeze", ink=d.mid, align="left")
    d.text("replay-subject", (184, 220, 98, 16), "Profile split only", ink=d.mid)
    d.rule("separation-top", (290, 24, 0.55, 36), "#C9D7DF")
    d.rule("separation-bottom", (290, 74, 0.55, 164), "#C9D7DF")
    # Each row tests the current packet. A failed test terminates admission for that packet.
    checks = (
        ("cap", "Wire cap met?", "Drop"),
        ("time", "Deadline feasible?", "Drop"),
        ("context", "Context fits?", "Defer"),
        ("gain", "Net value > 0?", "Drop"),
    )
    for i, (key, test, outcome) in enumerate(checks):
        y = 53 + i * 41
        d.shape(key, (311, y, 107, 28), "sky", test, bold=True)
        d.shape(
            key + "-fail",
            (452, y + 3, 47, 22),
            "honey" if outcome == "Defer" else "coral",
            outcome,
            shape="pill",
            size="small",
            bold=True,
        )
        d.arrow(key, key + "-fail")
        d.text(key + "-no", (418, y + 1, 34, 11), "No", ink=d.mid)
        d.text(key + "-yes", (369, y + 28, 23, 13), "Yes", ink=d.mid, align="left")
        if i:
            d.arrow(checks[i - 1][0], key, B, T)
    d.text("per-packet", (303, 23, 196, 19), "Test each packet in ranked order", ink=d.mid)
    d.arrow("scorer", "cap")
    d.module("keep", (311, 217, 107, 24), "mint", "Admit packet")
    d.arrow("gain", "keep", B, T)
    d.arrow("keep", "order")
    d.text("order", (434, 215.5, 68, 27), "Restore original\norder at end", ink=d.mid)
    return d


def idea_graph():
    """EIG sections 3.2–3.3. An illustrative eligible round with three active roles."""
    d = Figure("idea-graph", "EIG · Parallel edits and commit", "graph", "state-update", 246)
    d.header("a", "Shared state", 4, 2, 101)
    d.header("b", "Parallel edit selection", 120, 2, 235)
    d.header("c", "State after merging", 371, 2, 129)

    def snapshot(key, x, after=False):
        d.shape(key, (x, 32, 101, 117), "lilac" if after else "sky")
        d.text(
            key + "-title",
            (x, 35, 101, 14),
            "Updated graph" if after else "Frozen graph",
            "label",
            True,
            key,
        )
        # Node coordinates are identical in both panels. Added dependencies lie on clear chords.
        nodes = {
            "1": (x + 16, 80, "sky"),
            "2": (x + 50.5, 59, "sky"),
            "3": (x + 85, 80, "sky"),
            "4": (x + 72, 115, "sky"),
            "5": (x + 29, 115, "sky"),
        }
        d.network(key, nodes, ["21", "32", "43", "53"], diameter=16)
        if after:
            for a, b in ("31", "54"):
                d.arrow(key + "-" + a, key + "-" + b, None, None, parent=key, dash=True, hue="lilac")
        d.text(
            key + "-note",
            (x, 129, 101, 14),
            "Two links added" if after else "Encode + activate roles",
            parent=key,
        )

    snapshot("snapshot", 4)
    snapshot("updated", 394, True)
    d.text("active-roles", (122, 22, 94, 13), "Active role", "small", True)
    d.text("head", (216, 22, 82, 13), "Edit head output", "small", True)
    lanes = [
        ("mechanism", "Mechanism", "proposer", "Support", "31", "mint"),
        ("feasibility", "Feasibility", "critic", "Dependency", "54", "honey"),
        ("novelty", "Novelty", "examiner", "Skip", None, "coral"),
    ]
    for i, (key, title, role, action, pair, hue) in enumerate(lanes):
        y = 38 + i * 40
        d.shape(key, (125, y, 169, 32), hue)
        d.icon(key + "-agent", "agent", 131, y + 6, 20, hue, key)
        d.text(key + "-title", (153, y + 4, 60, 12), title, "label", True, key)
        d.text(key + "-role", (153, y + 16, 60, 12), role, parent=key, ink=d.mid)
        d.rule(key + "-split", (218, y + 4, 0.55, 24), "#ADBECB", key)
        d.text(key + "-action", (220, y + 4, 73, 12), action, "label", True, key)
        # Draw the direction as a connector to avoid a substituted arrow font in the PDF.
        if pair:
            d.text(key + "-from", (246, y + 16, 7, 12), pair[0], parent=key)
            d.text(key + "-to", (260, y + 16, 7, 12), pair[1], parent=key)
            d.arrow(key + "-from", key + "-to", parent=key, thin=True)
        else:
            d.text(key + "-pair", (220, y + 16, 73, 12), "No patch", parent=key)
        d.arrow("snapshot", key, (1, (y + 16 - 32) / 117), L)
    d.module("merge", (314, 62, 59, 40), "lilac", "Merge", "Apply edits")
    d.arrow("mechanism", "merge", R, (0, 0.25), via=[(304, 54), (304, 72)])
    d.arrow("feasibility", "merge", R, (0, 0.8))
    d.arrow("merge", "updated", R, (0, 50 / 117))
    d.rule("old-key", (305, 123, 13, 0.8), d.mid)
    d.text("old-label", (323, 117, 64, 13), "Existing link", align="left", ink=d.mid)
    for i in range(3):
        d.rule("new-key-" + str(i), (305 + i * 5, 140, 3, 0.95), d.roles["lilac"]["color"])
    d.text("new-label", (323, 134, 64, 13), "New link", align="left", ink=d.mid)
    # The commit head sees a new encoding after the merge, never the pre-merge state.
    d.module("reencode", (394, 174, 101, 38), "lilac", "Shared encoder", "Re-encode graph")
    d.arrow("updated", "reencode", B, T)
    d.shape("commit", (236, 160, 95, 66), "honey", "Commit?", shape="diamond", bold=True)
    d.arrow("reencode", "commit", L, R)
    d.text("commit-head", (331, 177, 63, 12), "Commit head", ink=d.mid)
    d.module("synthesis", (129, 174, 78, 38), "mint", "Synthesize", "One proposal")
    d.group("proposal", (49, 171, 46, 44))
    d.shape("document", (61, 173, 22, 26), "mint", parent="proposal")
    for i, w in enumerate([14, 12, 14, 8]):
        d.rule(f"line-{i}", (65, 178 + 5 * i, w, 0.95), d.mid, "document")
    d.text("output", (49, 202, 46, 13), "Proposal", "label", True, "proposal")
    d.arrow("commit", "synthesis", L, R)
    d.arrow("synthesis", "proposal", L, R)
    d.text("yes", (208, 177, 27, 12), "Yes", bold=True)
    d.arrow("commit", "snapshot", B, (0.15, 1), via=[(283.5, 239), (19.15, 239)], dash=True)
    d.text(
        "continue",
        (38, 226.5, 220, 11),
        "No · Reuse the updated graph and encoding next round",
        ink=d.mid,
    )
    return d


def s_dag():
    """S-DAG Algorithm 1 and section 3.3. Five illustrative subjects A–E, four retained."""
    d = Figure("s-dag", "S-DAG · Graph to expert team", "graph", "graph-mapping", 342, width=85)
    d.header("a", "Predict the subject graph", 4, 2, 233)
    d.group("question", (3, 33, 37, 44))
    d.icon("input", "query", 11, 34, 21, "sky", "question")
    d.text("input-label", (3, 58, 37, 12), "Query", parent="question")
    d.module("bert", (51, 39, 47, 32), "mint", "BERT", "Encoder")
    d.module("gnn", (111, 39, 53, 32), "lilac", "GNN", "Decoder")
    d.group("full", (178, 22, 60, 66))
    labels = "ABCDE"
    for j, letter in enumerate(labels):
        d.text("col-" + letter, (190 + j * 9, 22, 9, 9), letter, parent="full")
        d.text("row-" + letter, (180, 31 + j * 9, 10, 9), letter, parent="full")
        for i, column in enumerate(labels):
            color = "#90ACBF" if i != j else "#F1F4F7"
            d.rule("adj-" + letter + column, (191 + j * 9, 32 + i * 9, 7, 7), color, "full")
    d.text("full-label", (178, 77, 60, 11), "Initial graph", parent="full")
    d.arrow("question", "bert")
    d.arrow("bert", "gnn")
    d.arrow("full", "gnn", L, R)
    d.module("subjects", (4, 99, 63, 32), "lilac", "Node head", "Select nodes")
    d.module("edges", (83, 99, 63, 32), "lilac", "Edge head", "Direct links")
    d.module("profiles", (162, 99, 75, 32), "honey", "LLM profiles", "Skill by subject")
    d.arrow("gnn", "subjects", (0.27, 1), T, via=[(125.31, 82), (35.5, 82)])
    d.arrow("gnn", "edges", (0.73, 1), T, via=[(149.69, 90), (114.5, 90)])
    d.shape("subjects-dag", (4, 146, 142, 66), "sky")
    tones = dict(zip("ABCD", ("sky", "mint", "coral", "lilac")))
    pos = {"A": (22, 184), "B": (75, 168), "C": (75, 200), "D": (128, 184)}
    links = ["AB", "AC", "BD", "CD"]
    d.text("chosen", (6, 147, 138, 12), "Selected subjects", bold=True, parent="subjects-dag")
    d.network("subjects-dag", {k: (x, y, tones[k]) for k, (x, y) in pos.items()}, links, diameter=15)
    d.arrow("subjects", "subjects-dag", B, ((35.5 - 4) / 142, 0))
    d.arrow("edges", "subjects-dag", B, ((114.5 - 4) / 142, 0))
    d.module("assign", (162, 159, 75, 40), "honey", "Match experts", "One per subject")
    d.arrow("profiles", "assign", B, T)
    d.arrow("subjects-dag", "assign")
    d.header("b", "Route expert responses", 4, 216, 152)
    d.shape("team", (4, 241, 233, 96), None, stroke="#B8C9D4")
    d.arrow("assign", "team", B, ((199.5 - 4) / 233, 0))
    d.text(
        "shared-input",
        (6, 243, 229, 12),
        "Every expert also receives the original query.",
        parent="team",
    )
    # Matching coordinates and letter codes let readers track the graph in monochrome.
    for letter, (cx, cy) in {"A": (30, 295), "B": (101, 271), "C": (101, 319), "D": (172, 295)}.items():
        key = "expert-" + letter
        d.shape(key, (cx - 20, cy - 13, 40, 26), tones[letter], parent="team")
        d.icon(key + "-icon", "agent", cx - 17, cy - 9, 18, tones[letter], key)
        d.text(key + "-id", (cx + 2, cy - 7, 15, 14), letter, "label", True, key)
    for a, b in links:
        d.arrow("expert-" + a, "expert-" + b, None, None, parent="team")
    d.text("answer", (204, 286, 32, 18), "Answer", bold=True, parent="team")
    d.arrow("expert-D", "answer", parent="team")
    return d
