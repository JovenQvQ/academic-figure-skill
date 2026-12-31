"""Original explanatory views of four published algorithms. See index.html for scope."""

from diagram import B, Figure, L, R, T


def hybridflow():
    """Algorithm 1. One frontier state above, the executor and resource update below."""
    d = Figure("hybridflow", "HybridFlow · Scheduler and executor", "routing", "overview-detail", 234)
    d.header("a", "Dependency-aware scheduling", 4, 2, 496)

    # 16 pt between ordinary stages, with a wider final gap for the condition.
    # Both panels use the same x coordinates for execution and its output.
    d.group("input", (4, 39, 34, 38))
    d.icon("question", "query", 10, 39, 22, "sky", "input")
    d.text("input-label", (4, 63, 34, 14), "Query", "label", parent="input")
    d.module("planner", (54, 42, 54, 32), None, "Planner", "SLM")
    d.shape("tasks", (124, 26, 112, 64), None)
    d.text("tasks-title", (124, 29, 112, 12), "Validated task DAG", "label", True, "tasks")
    d.network(
        "tasks",
        {
            "1": (137, 64, "mint"),
            "2": (166, 51, "sky"),
            "3": (166, 77, "sky"),
            "4": (194, 51, None),
            "5": (194, 77, None),
            "6": (223, 64, None),
        },
        ["12", "13", "24", "25", "35", "46", "56"],
        focus="2",
    )
    d.shape("queue", (252, 26, 70, 64), None)
    d.text("queue-title", (252, 29, 70, 12), "Ready queue", "label", True, "queue")
    for i, x in enumerate((275, 299), 2):
        d.badge("ready-" + str(i), x, 58, str(i), "sky", "queue", 16, weight=1.35 if i == 2 else None)
    d.text("frontier", (252, 72, 70, 12), "After task 1", parent="queue")
    d.module("run", (338, 42, 72, 32), "sky", "Route & run", "Task 2 in (b)")
    d.module("aggregate", (438, 42, 62, 32), None, "Aggregate", "In DAG order")
    for a, b in [
        ("input", "planner"),
        ("planner", "tasks"),
        ("tasks", "queue"),
        ("queue", "run"),
    ]:
        d.arrow(a, b)
    d.condition(d.arrow("run", "aggregate"), "done", "Done")
    d.arrow("run", "queue", B, B, via=[(374, 108), (287, 108)], dash=True)
    d.text("unblock", (291, 93, 79, 12), "New ready tasks", ink=d.mid)

    d.header("b", "Routing task 2 under the current budget", 4, 102, 496, title_width=248)
    # Match the two rows to the tips of the diamond and its sloping ports.
    top, row_height, gap = 126, 32, 18
    bottom = top + row_height + gap
    mid = (top + bottom + row_height) / 2
    for x, above, below in [
        (
            4,
            ("task", None, "Task", "Input text"),
            ("usage", "mint", "API cost", "Elapsed time"),
        ),
        (
            88,
            ("embedding", None, "Embed", "Task vector"),
            ("budget", "mint", "Track usage", "Current state"),
        ),
        (
            172,
            ("utility", None, "Predict", "Cloud utility"),
            ("threshold", None, "Adapt", "Threshold"),
        ),
    ]:
        for y, (key, hue, title, note) in ((top, above), (bottom, below)):
            if key == "task":
                d.shape(key, (x, y, 68, row_height), None)
                d.badge("executing-2", x + 14, y + 16, "2", "sky", key, 16, weight=1.35)
                d.text("task-title", (x + 23, y + 4, 43, 12), title, "label", True, key)
                d.text("task-note", (x + 23, y + 16, 43, 12), note, parent=key)
            else:
                d.module(key, (x, y, 68, row_height), hue, title, note)
    for a, b in [
        ("task", "embedding"),
        ("embedding", "utility"),
        ("usage", "budget"),
        ("budget", "threshold"),
    ]:
        d.arrow(a, b)
    d.arrow("budget", "utility", T, B, via=[(122, mid), (206, mid)])
    span = 2 * row_height + gap
    d.shape(
        "decision", (250, top, 76, span), "honey", "Utility >\nthreshold?", shape="diamond", bold=True
    )
    inset = row_height / (2 * span)
    for source, target, dy, label in [
        ("utility", "cloud", inset, "Yes"),
        ("threshold", "edge", 1 - inset, "No"),
    ]:
        d.arrow(source, "decision", R, (0.5 - inset, dy))
        branch = d.arrow("decision", target, (0.5 + inset, dy), L)
        d.condition(branch, label.lower(), label, dx=2, dy=-8, bold=True)
    d.module("cloud", (338, top, 72, row_height), "sky", "Cloud", "LLM", "cloud")
    d.module("edge", (338, bottom, 72, row_height), "coral", "Edge", "SLM", "edge")
    d.module("record", (438, mid - 16, 52, 32), None, "Record", "Result")
    d.arrow("cloud", "record", R, T, via=[(464, top + 16)])
    d.arrow("edge", "record", R, B, via=[(464, bottom + 16)])
    d.arrow("record", "usage", R, B, via=[(500, mid), (500, 228), (38, 228)], dash=True, hue="mint")
    d.text(
        "update",
        (118, 212, 302, 12),
        "Update time and cost for the next task",
        ink=d.mid,
    )
    return d


def bandmas():
    """Section IV and Algorithm 1. Illustrative three-packet replay and adaptive admission."""
    d = Figure("bandmas", "BANDMAS · Training and admission", "exchange", "offline-online", 236)
    d.header("a", "Online packet ranking", 4, 2, 278)
    d.header("b", "Offline replay", 4, 114, 156)
    d.header("c", "Adaptive admission", 302, 2, 198)
    d.group("source", (4, 45, 40, 42))
    d.icon("sender", "message", 11, 45, 26, "mint", "source")
    d.text("message", (4, 73, 40, 14), "Message", "label", parent="source")
    d.shape("types", (60, 26, 100, 80), None)
    d.text("typed-title", (60, 28, 100, 12), "Typed packets", "label", True, "types")
    for i, (kind, hue) in enumerate(
        zip(("Claim", "Evidence", "Uncertainty", "Request"), ("sky", "mint", "lilac", "honey"))
    ):
        y = 43 + 15 * i
        key = f"field-{i}"
        d.shape(key, (68, y, 84, 12), None, stroke="none", parent="types")
        d.rule(key + "-stripe", (73, y + 2, 2.2, 8), d.roles[hue]["color"], key)
        d.text(key + "-name", (79, y, 70, 12), kind, parent=key, align="left")
    d.module("scorer", (180, 45, 102, 42), "lilac", "Frozen predictor", "Rank by packet value")
    d.arrow("source", "types")
    d.arrow("types", "scorer")
    # Both contrasts use the same three columns, with a centered comparison label.
    for name, title, y, left, right in (
        ("suff", "Sufficiency", 138, "p", ""),
        ("nec", "Necessity", 188, "pqr", "qr"),
    ):
        d.shape(name, (4, y, 156, 42), None)
        d.text(name + "-name", (8, y + 3, 148, 12), title, "small", True, name)
        for j, tokens in enumerate((left, right)):
            cx = 42 + j * 80
            if not tokens:
                d.text("empty", (cx - 27, y + 18, 54, 16), "No packets", parent=name)
            for k, s in enumerate(tokens):
                dx = cx + (k - (len(tokens) - 1) / 2) * 19
                d.shape(
                    name + f"-{j}-" + s,
                    (dx - 8, y + 18, 16, 16),
                    "sky" if s == "p" else None,
                    s,
                    name,
                    white=(s != "p"),
                    bold=(s == "p"),
                    italic=True,
                )
        d.text(name + "-versus", (71, y + 18, 22, 16), "vs.", parent=name, ink=d.mid)
    d.shape("effect", (180, 155, 102, 58), None)
    d.text("effect-title", (180, 161, 102, 12), "Mean utility change", "label", True, "effect")
    d.text("effect-note", (180, 173, 102, 12), "Replay effect for p", parent="effect")
    d.rule("effect-divider", (188, 189, 86, 0.55), "#B8C9D4", "effect")
    d.text("replay-subject", (180, 194, 102, 12), "Profile split only", parent="effect", ink=d.mid)
    for key, y, port in [("suff", 159, 0.25), ("nec", 209, 0.75)]:
        d.arrow(key, "effect", R, (0, port), via=[(170, y), (170, 155 + port * 58)])
    handoff = d.arrow("effect", "scorer", T, B, dash=True, hue="lilac")
    d.condition(handoff, "fit", "Fit once,\nthen freeze", dx=27, dy=0)
    d.rule("separation-top", (292, 26, 0.55, 33), "#C9D7DF")
    d.rule("separation-bottom", (292, 73, 0.55, 157), "#C9D7DF")
    # Each row tests the current packet. Use the same center, height and pitch for all five rows.
    checks = (
        ("cap", "Wire cap met?", "Drop"),
        ("time", "Deadline feasible?", "Drop"),
        ("context", "Context fits?", "Defer"),
        ("gain", "Net value > 0?", "Drop"),
    )
    for i, (key, test, outcome) in enumerate(checks):
        y = 54 + i * 38
        d.shape(key, (302, y, 114, 24), None, test, bold=True)
        d.shape(
            key + "-fail",
            (446, y, 54, 24),
            "honey" if outcome == "Defer" else "coral",
            outcome,
            shape="pill",
            size="small",
            bold=True,
        )
        d.condition(d.arrow(key, key + "-fail"), key + "-no", "No", dy=-8)
        next_step = checks[i + 1][0] if i + 1 < len(checks) else "keep"
        d.condition(d.arrow(key, next_step, B, T), key + "-yes", "Yes", dx=12, dy=0)
    d.text("per-packet", (302, 26, 198, 18), "Test each packet in ranked order", ink=d.mid)
    d.arrow("scorer", "cap")
    d.module("keep", (302, 206, 114, 24), "mint", "Admit packet")
    d.arrow("keep", "order")
    d.text("order", (446, 206, 54, 24), "Restore\ninput order", ink=d.mid)
    d.phase("ranking", (0, 21, 287, 90), "mint", {"source", "types", "scorer"})
    d.phase("replay", (0, 133, 287, 102), "sky", {"suff", "nec", "effect"})
    return d


def idea_graph():
    """EIG sections 3.2–3.3. An illustrative eligible round with three active roles."""
    d = Figure("idea-graph", "EIG · Parallel edits and commit", "graph", "state-update", 230)
    # Three equal gutters. Both graphs span precisely the three edit lanes.
    d.header("a", "Shared state", 4, 2, 101)
    d.header("b", "Parallel edit selection", 123, 2, 258)
    d.header("c", "Merged state", 399, 2, 101)

    def snapshot(key, x, after=False):
        d.shape(key, (x, 36, 101, 112), None)
        d.text(
            key + "-title",
            (x, 40, 101, 12),
            "Updated graph" if after else "Frozen graph",
            "label",
            True,
            key,
        )
        nodes = {
            "1": (x + 16, 84, "sky"),
            "2": (x + 50.5, 63, "sky"),
            "3": (x + 85, 84, "sky"),
            "4": (x + 72, 116, "sky"),
            "5": (x + 29, 116, "sky"),
        }
        d.network(key, nodes, ["21", "32", "43", "53"], diameter=16)
        if after:
            for pair, code, hue in [("31", "S", "lilac"), ("54", "D", "mint")]:
                a, b = pair
                d.arrow(key + "-" + a, key + "-" + b, None, None, parent=key, dash=True, hue=hue)
                d.text(
                    "change-" + code,
                    (x + 45.5, 72, 10, 11) if code == "S" else (x + 47, 104.5, 10, 11),
                    code,
                    bold=True,
                    parent=key,
                    ink=d.roles[hue]["color"],
                )
        d.text(
            key + "-note",
            (x, 130, 101, 12),
            "Two links added" if after else "Encode + activate roles",
            parent=key,
        )

    snapshot("snapshot", 4)
    snapshot("updated", 399, True)
    d.text("active-roles", (123, 21, 96, 12), "Active role", "small", True)
    d.text("head", (219, 21, 77, 12), "Edit head output", "small", True)
    lanes = [
        ("mechanism", "Mechanism", "proposer", "Support", "31", "lilac"),
        ("feasibility", "Feasibility", "critic", "Dependency", "54", "mint"),
        ("novelty", "Novelty", "examiner", "Skip", None, None),
    ]
    for i, (key, title, role, action, pair, hue) in enumerate(lanes):
        y = 36 + i * 40
        d.shape(key, (123, y, 173, 32), hue)
        d.icon(key + "-agent", "agent", 129, y + 6, 20, hue or "sky", key)
        d.text(key + "-title", (153, y + 4, 60, 12), title, "label", True, key)
        d.text(key + "-role", (153, y + 16, 60, 12), role, parent=key, ink=d.mid)
        d.rule(key + "-split", (219, y + 4, 0.55, 24), "#ADBECB", key)
        d.text(key + "-action", (221, y + 4, 73, 12), action, "label", True, key)
        if pair:
            d.text(key + "-from", (246, y + 16, 7, 12), pair[0], parent=key)
            d.text(key + "-to", (262, y + 16, 7, 12), pair[1], parent=key)
            d.arrow(key + "-from", key + "-to", parent=key, thin=True, hue=hue)
        else:
            d.text(key + "-pair", (221, y + 16, 73, 12), "No patch", parent=key)
        d.arrow("snapshot", key, (1, (y + 16 - 36) / 112), L)
    d.module("merge", (314, 56, 67, 32), None, "Merge", "Apply edits")
    # Each nonempty patch bends at the same x and travels 12 pt to the merge port.
    for key, y, port in [("mechanism", 52, 0.25), ("feasibility", 92, 0.75)]:
        d.arrow(key, "merge", R, (0, port), via=[(305, y), (305, 56 + port * 32)])
    d.arrow("merge", "updated", R, (0, 36 / 112))
    d.rule("old-key", (314, 109, 11, 0.8), d.mid)
    d.text("old-label", (329, 103, 56, 12), "Existing link", align="left", ink=d.mid)
    for y, code, label, hue in [(125, "S", "Support", "lilac"), (141, "D", "Dependency", "mint")]:
        for i in range(3):
            d.rule(f"new-key-{code}-{i}", (314 + i * 4, y, 2.5, 0.95), d.roles[hue]["color"])
        d.text("new-label-" + code, (329, y - 6, 62, 12), code + " · " + label, align="left", ink=d.mid)
    # A common baseline and equal gaps make the reverse reading order easy to follow.
    d.module("reencode", (399, 166, 101, 32), None, "Shared encoder", "Re-encode graph")
    d.arrow("updated", "reencode", B, T)
    d.shape("commit", (265, 156, 80, 52), "honey", "Commit?", shape="diamond", bold=True)
    d.condition(d.arrow("reencode", "commit", L, R), "commit-head", "Commit head")
    d.module("synthesis", (123, 166, 88, 32), None, "Synthesize", "One proposal")
    d.group("proposal", (34, 161, 41, 42))
    d.shape("document", (41.5, 161, 26, 26), "sky", parent="proposal")
    for i, w in enumerate([16, 14, 16, 10]):
        d.rule(f"line-{i}", (46.5, 166 + 5 * i, w, 0.95), d.mid, "document")
    d.text("output", (34, 189, 41, 14), "Proposal", "label", True, "proposal")
    d.condition(d.arrow("commit", "synthesis", L, R), "yes", "Yes", bold=True)
    d.arrow("synthesis", "proposal", L, R)
    d.arrow("commit", "snapshot", B, (13 / 101, 1), via=[(305, 224), (17, 224)], dash=True)
    d.text(
        "continue", (51, 209, 220, 12), "No · Reuse the updated graph and encoding next round", ink=d.mid
    )
    return d


def s_dag():
    """S-DAG Algorithm 1 and section 3.3. Five illustrative subjects A–E, four retained."""
    d = Figure("s-dag", "S-DAG · Graph to expert team", "graph", "graph-mapping", 329, width=85)
    d.header("a", "Predict the subject graph", 4, 2, 233)
    # The 12 pt gutters divide the main modules. The grid has a tight bounding box.
    d.group("question", (4, 37, 29, 36))
    d.icon("input", "query", 8, 37, 21, "sky", "question")
    d.text("input-label", (4, 60, 29, 12), "Query", parent="question")
    d.module("bert", (45, 39, 47, 32), None, "BERT", "Encoder")
    d.module("gnn", (104, 39, 47, 32), None, "GNN", "Decoder")
    d.group("full", (171.5, 22, 57, 66))
    labels = "ABCDE"
    tones = dict(zip("ABCD", ("sky", "mint", "coral", "lilac")))
    for j, letter in enumerate(labels):
        ink = d.roles[tones[letter]]["color"] if letter in tones else d.mid
        d.text("col-" + letter, (182 + j * 9, 22, 9, 9), letter, bold=True, parent="full", ink=ink)
        d.text("row-" + letter, (172, 31 + j * 9, 10, 9), letter, bold=True, parent="full", ink=ink)
        for i, column in enumerate(labels):
            color = "#90ACBF" if i != j else "#F1F4F7"
            d.rule("adj-" + letter + column, (183 + j * 9, 32 + i * 9, 7, 7), color, "full")
    d.text("full-label", (171.5, 77, 57, 11), "Initial graph", parent="full")
    d.arrow("question", "bert")
    d.arrow("bert", "gnn")
    d.arrow("full", "gnn", L, R)
    d.module("subjects", (4, 94, 67.5, 32), None, "Node head", "Select nodes")
    d.module("edges", (83.5, 94, 67.5, 32), None, "Edge head", "Direct links")
    d.module("profiles", (163, 94, 74, 32), "honey", "LLM profiles", "Skill by subject")
    d.arrow("gnn", "subjects", (5 / 47, 1), T, via=[(109, 82.5), (37.75, 82.5)])
    d.arrow("gnn", "edges", (13.25 / 47, 1), T)
    d.shape("subjects-dag", (4, 138, 147, 68), None, stroke="#B8C9D4")
    pos = {"A": (22.5, 177), "B": (77.5, 162), "C": (77.5, 192), "D": (132.5, 177)}
    links = ["AB", "AC", "BD", "CD"]
    d.text("chosen", (4, 140, 147, 12), "A–D selected · E omitted", bold=True, parent="subjects-dag")
    d.network("subjects-dag", {k: (x, y, tones[k]) for k, (x, y) in pos.items()}, links, diameter=15)
    for key, x in [("subjects", 37.75), ("edges", 117.25)]:
        d.arrow(key, "subjects-dag", B, ((x - 4) / 147, 0))
    d.module("assign", (163, 161, 74, 32), "honey", "Match experts", "One per subject")
    d.arrow("profiles", "assign", B, T)
    d.arrow("subjects-dag", "assign", (1, 39 / 68), L)
    d.header("b", "Route expert responses", 4, 212, 147)
    d.shape("team", (4, 236, 233, 88), None, stroke="#B8C9D4")
    d.arrow("assign", "team", B, ((200 - 4) / 233, 0))
    d.text(
        "shared-input",
        (10, 239, 221, 12),
        "Every expert also receives the original query.",
        parent="team",
    )
    # Keep B/C on the bisector of A/D, leaving space after the answer label.
    for letter, (cx, cy) in {"A": (32, 287), "B": (98, 268), "C": (98, 306), "D": (164, 287)}.items():
        key = "expert-" + letter
        d.shape(key, (cx - 20, cy - 13, 40, 26), tones[letter], parent="team")
        d.icon(key + "-icon", "agent", cx - 17, cy - 9, 18, tones[letter], key)
        d.text(key + "-id", (cx + 2, cy - 7, 15, 14), letter, "label", True, key)
    for a, b in links:
        d.arrow("expert-" + a, "expert-" + b, None, None, parent="team")
    d.text("answer", (196, 278, 36, 18), "Answer", bold=True, parent="team")
    d.arrow("expert-D", "answer", parent="team")
    return d
