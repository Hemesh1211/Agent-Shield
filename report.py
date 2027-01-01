from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from datetime import datetime, timezone
from io import BytesIO
from collections import Counter


def render(events, valid, reviews=()):
    b = BytesIO()
    c = Canvas(b, pagesize=(842, 595))
    c.setTitle("AgentShield | Security review")

    def box(x, y, w, h, color):
        c.setFillColor(HexColor(color))
        c.rect(x, y, w, h, fill=1, stroke=0)

    def label(x, y, value, size=10, color="#182943", bold=False):
        c.setFillColor(HexColor(color))
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        c.drawString(x, y, str(value))

    def stamp(ts):
        return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d %H:%M")

    rid = events[0]["hash"][:12] if events else "EMPTY"
    counts = Counter(d["decision"] for d in events)
    import json

    def reason(d):
        if d["action"] == "Policy":
            try:
                cfg = json.loads(d["reason"])
                return "Stop %s / Tickets %s / Threshold %s" % (
                    "on" if cfg["paused"] else "off",
                    "on" if cfg["tickets"] else "off",
                    cfg["threshold"],
                )
            except Exception:
                pass
        if d["reply"] == "Emergency stop active":
            return "Emergency stop"
        return d["reason"]

    box(0, 477, 842, 118, "#142239")
    label(36, 545, "AgentShield   /   Security summary", 25, "#FFFFFF", True)
    label(
        36,
        512,
        "Snapshot "
        + rid
        + "   /   "
        + stamp(datetime.now().timestamp())
        + " UTC   /   "
        + stamp(datetime.now().timestamp() + 19800)
        + " IST",
        11,
        "#BBD5FE",
    )
    label(
        650,
        547,
        "Chain consistent" if valid else "CHAIN FAILED",
        14,
        "#B2F7D0" if valid else "#FFBBBB",
        True,
    )
    label(
        36,
        440,
        f"{len(events)} events    /    {counts['Blocked']} blocked    /    {sum(x['stage']=='Investigating' for x in reviews)} investigations open",
        16,
        bold=True,
    )
    label(36, 403, "Decisions", 14, bold=True)
    for i, (k, v) in enumerate(sorted(counts.items())):
        y = 375 - 24 * i
        label(36, y, k)
        box(148, y, 155, 7, "#E5EDFA")
        box(148, y, 155 * v / max(1, len(events)), 7, "#386DD3")
        label(318, y, v)
    label(408, 403, "Risk distribution", 14, bold=True)
    for i, (k, l, h, color) in enumerate(
        [
            ("High", 65, 101, "#CD4155"),
            ("Medium", 35, 65, "#D89517"),
            ("Low", 0, 35, "#149575"),
        ]
    ):
        n = sum(l <= x["risk"] < h for x in events)
        y = 375 - i * 24
        label(408, y, k)
        box(493, y, 236, 7, "#E5EDFA")
        box(493, y, 236 * n / max(1, len(events)), 7, color)
        label(747, y, n)
    label(408, 277, "Latest reviews", 14, bold=True)
    for i, r in enumerate(reviews[:7]):
        label(
            408,
            249 - i * 22,
            f"#{r['event']}   {r['stage']}    /    {r['reviewer'][:18]}   /   {stamp(r['updated'])} UTC",
            9,
        )
    if not reviews:
        label(408, 248, "No investigations recorded.")
    label(
        36,
        62,
        "Review open cases and verify unusual sign-ins. Risk bands are fixed at 35 and 65. Ticket counts describe events.",
        10,
    )
    label(
        36,
        30,
        "CONFIDENTIAL    /    Prompt excerpts and investigation notes excluded",
        9,
        "#546681",
    )
    c.showPage()
    for start in range(0, max(1, len(events)), 16):
        box(0, 515, 842, 80, "#142239")
        label(30, 552, "AgentShield   /   Audit review", 22, "#FFFFFF", True)
        label(
            30,
            530,
            "Snapshot "
            + rid
            + "     Generated "
            + stamp(datetime.now().timestamp())
            + " UTC",
            10,
            "#BBD5FE",
        )
        label(
            665,
            548,
            "Chain " + ("consistent" if valid else "FAILED"),
            13,
            "#9AF4C2" if valid else "#FF8877",
            True,
        )
        for i, (name, n) in enumerate(
            [
                ("Events", len(events)),
                ("Allowed", counts["Allowed"]),
                ("Blocked", counts["Blocked"]),
                ("Review requests", counts["Pending"]),
                ("Errors", counts["Error"]),
            ]
        ):
            x = 30 + i * 158
            label(x, 485, f"{name}   {n}", 11, bold=True)
            box(x, 471, 137, 5, "#E7EEF9")
            box(
                x,
                471,
                137 * n / max(1, len(events)),
                5,
                "#DC5454" if i == 2 else "#3476EF",
            )
        cols = [32, 67, 166, 266, 370, 453, 524, 561]
        for x, h in zip(
            cols,
            [
                "ID",
                "Time UTC",
                "Time IST",
                "Actor",
                "Action",
                "Decision",
                "Risk",
                "Reason",
            ],
        ):
            label(x, 441, h, 10, "#3463A1", True)
        for i, d in enumerate(events[start : start + 16]):
            y = 417 - i * 22
            if i % 2 == 0:
                box(28, y - 6, 786, 21, "#EFF4FB")
            for x, v, stop in zip(
                cols,
                [
                    d["id"],
                    stamp(d["ts"]),
                    stamp(d["ts"] + 19800),
                    d["actor"],
                    d["action"],
                    d["decision"],
                    d["risk"],
                    reason(d),
                ],
                cols[1:] + [810],
            ):
                v = str(v)
                if c.stringWidth(v, "Helvetica", 9) > stop - x - 4:
                    while c.stringWidth(v + "...", "Helvetica", 9) > stop - x - 4:
                        v = v[:-1]
                    v += "..."
                label(
                    x,
                    y,
                    v,
                    9,
                    (
                        (
                            "#B73546"
                            if d["risk"] >= 65
                            else "#A35E00" if d["risk"] >= 35 else "#107256"
                        )
                        if x == 524
                        else "#182943"
                    ),
                )
        label(
            30,
            43,
            "Review blocked events and failed sign-ins. See JSON for full reasons. Counts describe events, not outstanding tickets.",
            10,
        )
        label(30, 22, "Confidential   /   Prompt excerpts omitted", 9, "#546681")
        label(758, 22, f"Log {start//16+1}", 9)
        c.showPage()
    c.save()
    return b.getvalue()
