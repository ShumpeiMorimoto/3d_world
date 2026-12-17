from your_package.shot_review.verdict import Review

HEADER = ("image", "sky", "spread", "black", "sat", "white", "flat", "verdict")


def format_row(name: str, r: Review) -> tuple[str, ...]:
    return (
        name,
        f"{r.sky_frac:.2f}",
        f"{r.haze.luma_spread:.2f}",
        f"{r.haze.black_level:.2f}",
        f"{r.haze.mean_sat:.2f}",
        f"{r.haze.white_frac:.2f}",
        f"{r.flat:.2f}",
        ",".join(r.defects) or "ok",
    )


def format_table(rows: list[tuple[str, Review]]) -> str:
    cells = [HEADER] + [format_row(n, r) for n, r in rows]
    widths = [max(len(c[i]) for c in cells) for i in range(len(HEADER))]
    return "\n".join(
        "  ".join(v.ljust(w) for v, w in zip(c, widths, strict=True)).rstrip() for c in cells
    )
