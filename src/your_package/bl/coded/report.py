from dataclasses import dataclass, field

from your_package.bl.coded.style import STYLE


@dataclass
class AssetReport:
    name: str
    kind: str
    tris: int = 0
    colors: int = 0
    size: tuple[float, float, float] = (0.0, 0.0, 0.0)
    failures: list[str] = field(default_factory=list)
    error: str = ""
    seconds: float = 0.0
    blank: float = -1.0
    nonaxis: float = -1.0
    feat: float = -1.0
    tiny: float = -1.0

    @classmethod
    def from_json(cls, raw: dict[str, object]) -> "AssetReport":
        size = raw["size"]
        failures = raw["failures"]
        assert isinstance(size, list) and isinstance(failures, list)
        return cls(
            name=str(raw["name"]),
            kind=str(raw["kind"]),
            tris=int(str(raw["tris"])),
            colors=int(str(raw["colors"])),
            size=(float(size[0]), float(size[1]), float(size[2])),
            failures=[str(f) for f in failures],
            error=str(raw["error"]),
            seconds=float(str(raw["seconds"])),
            blank=float(str(raw.get("blank", -1.0))),
            nonaxis=float(str(raw.get("nonaxis", -1.0))),
            feat=float(str(raw.get("feat", -1.0))),
            tiny=float(str(raw.get("tiny", -1.0))),
        )

    @property
    def ok(self) -> bool:
        return not self.failures and not self.error


def format_table(rows: list[AssetReport]) -> str:
    size = "size w x d x h (m)"
    head = (
        f"{'name':<18}{'kind':<10}{'tris':>6}{'col':>4}  {size:<22}{'blank':>6} "
        f"{'nonax':>6}{'feat':>6}{'tiny':>7} {'check':<6} detail"
    )
    lines = [head, "-" * len(head)]
    order = list(STYLE)
    for r in sorted(rows, key=lambda r: (order.index(r.kind), r.name)):
        w, d, h = r.size
        blank = f"{r.blank:.1f}" if r.blank >= 0 else "-"
        fine = (
            f"{r.nonaxis:>6.2f}{r.feat:>6.1f}{r.tiny:>7.4f}"
            if r.nonaxis >= 0
            else f"{'-':>6}{'-':>6}{'-':>7}"
        )
        detail = r.error.splitlines()[-1] if r.error else "; ".join(r.failures)
        lines.append(
            f"{r.name:<18}{r.kind:<10}{r.tris:>6}{r.colors:>4}  {w:>6.2f} x {d:.2f} x {h:.2f}   "
            f"{blank:>6} {fine} {'ok' if r.ok else 'FAIL':<6} {detail}"
        )
    return "\n".join(lines)


def pass_rates(rows: list[AssetReport]) -> str:
    parts = []
    for kind in STYLE:
        sub = [r for r in rows if r.kind == kind]
        if sub:
            parts.append(f"{kind} {sum(r.ok for r in sub)}/{len(sub)}")
    return "pass: " + ", ".join(parts)
