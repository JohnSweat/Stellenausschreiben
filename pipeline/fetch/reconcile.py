"""Pure Functional Core für den täglichen Stellen-Abgleich (Delta + 2-Tage-Bestätigung).

KISS, YAGNI, immutable Datenstrukturen, flache Guard Clauses, Fail Fast:
- Keine I/O, keine Zeit-Seiteneffekte (`today_iso` wird explizit übergeben), keine Mutation von Eingaben.
- Neue Stellen werden nie blockiert; nur auffällige Rückgänge werden erst nach 2 Tagen bestätigt entfernt.
"""
# >>> AGY [2026-12-18] Functional Core: Delta-Abgleich & 2-Tage-Bestätigung (KISS/DRY/YAGNI)
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class DropPolicy:
    small_source_max: int = 14   # Quellen < 15 Stellen: normale Fluktuation direkt bereinigen
    small_max_drop: int = 3      # Bis zu 3 Stellen weniger bei kleinen Quellen sofort zulassen
    small_min_ratio: float = 0.5 # Oder mind. 50 % erhalten bei kleinen Quellen
    min_ratio: float = 0.85      # Große Quellen (>= 15 Stellen): ab < 85 % greift 2-Tage-Prüfung
    confirm_days: int = 1        # Fehlt an >= 2 Kalendertagen (today - _miss >= 1 Tag) -> entfernen


@dataclass(frozen=True)
class DropDecision:
    mode: str     # "apply" | "confirm"
    reason: str


@dataclass(frozen=True)
class ReconcileResult:
    kept: tuple[dict[str, Any], ...]
    removed: tuple[dict[str, Any], ...]
    decision: DropDecision


DEFAULT_POLICY = DropPolicy()
UNBELEGT = "Quelle nennt keine Gesamtzahl"


def parse_iso_date(raw: str) -> date:
    """Striktes YYYY-MM-DD-Parsing (Fail Fast bei leerem oder ungültigem Datum)."""
    if not isinstance(raw, str) or len(raw) != 10:
        raise ValueError(f"Ungültiges ISO-Datum (erwartet YYYY-MM-DD): {raw!r}")
    return date.fromisoformat(raw)


def validate_policy(policy: DropPolicy) -> None:
    """Validiert Policy-Grenzen sofort (Fail Fast)."""
    checks = (
        (policy.small_source_max >= 0, f"small_source_max muss >= 0 sein: {policy.small_source_max}"),
        (policy.small_max_drop >= 0, f"small_max_drop muss >= 0 sein: {policy.small_max_drop}"),
        (0.0 < policy.small_min_ratio <= 1.0, f"small_min_ratio muss in (0, 1] liegen: {policy.small_min_ratio}"),
        (0.0 < policy.min_ratio <= 1.0, f"min_ratio muss in (0, 1] liegen: {policy.min_ratio}"),
        (policy.confirm_days >= 1, f"confirm_days muss >= 1 sein: {policy.confirm_days}"),
    )
    for ok, msg in checks:
        if not ok:
            raise ValueError(msg)


def _validate_count(value: int, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} muss eine nicht-negative Ganzzahl sein: {value!r}")


def _classify_small_source(known: int, live: int, policy: DropPolicy) -> DropDecision:
    drop = known - live
    if drop <= policy.small_max_drop or live >= policy.small_min_ratio * known:
        return DropDecision("apply", f"kleine Quelle: {live}/{known}")
    return DropDecision("confirm", f"starker Rückgang ({live}/{known}, 2-Tage-Prüfung)")


def classify_drop(known: int, live: int, policy: DropPolicy = DEFAULT_POLICY) -> DropDecision:
    """Bestimmt rein funktional, ob fehlende Stellen direkt entfernt oder 2 Tage geprüft werden."""
    validate_policy(policy)
    _validate_count(known, "known")
    _validate_count(live, "live")

    if known == 0:
        return DropDecision("apply", "erster Abruf")
    if live >= known:
        return DropDecision("apply", "kein Rückgang")
    if live == 0 and known >= 2:
        return DropDecision("confirm", f"0 statt {known} Stellen (2-Tage-Prüfung)")
    if known <= policy.small_source_max:
        return _classify_small_source(known, live, policy)
    if live >= policy.min_ratio * known:
        return DropDecision("apply", f"{live}/{known} (>= {policy.min_ratio:.0%})")
    return DropDecision("confirm", f"nur {live}/{known} (< {policy.min_ratio:.0%}, 2-Tage-Prüfung)")


def clear_miss_flag(job: Mapping[str, Any]) -> dict[str, Any]:
    """Gibt eine neue Kopie ohne interne Karenz-Flags zurück (immutable)."""
    return {k: v for k, v in job.items() if k not in ("_miss", "_frozen")}


def hold_missing_job(job: Mapping[str, Any], today_iso: str) -> dict[str, Any]:
    """Markiert eine fehlende Stelle immutabel für die 2-Tage-Prüfung."""
    parse_iso_date(today_iso)
    existing = job.get("_miss")
    first_miss = today_iso
    if existing:
        parse_iso_date(str(existing))
        first_miss = str(existing)
    return {**job, "_frozen": True, "_miss": first_miss}


def is_confirmed_missing(job: Mapping[str, Any], today: date, confirm_days: int) -> bool:
    """True, wenn die Stelle seit mindestens `confirm_days` Tagen als fehlend vorgemerkt ist."""
    raw = job.get("_miss")
    if not raw:
        return False
    miss_date = parse_iso_date(str(raw))
    return (today - miss_date).days >= confirm_days


def reconcile_missing(
    missing: Sequence[Mapping[str, Any]],
    known_count: int,
    live_count: int,
    today_iso: str,
    policy: DropPolicy = DEFAULT_POLICY,
    belegt: bool = True,
) -> ReconcileResult:
    """Entscheidet immutabel für alle aktuell fehlenden Stellen: behalten (Karenz) vs. entfernen.
    belegt=False: Die Quelle nennt keine Gesamtzahl. Dann ist nicht erkennbar, ob eine Stelle weg ist oder nur nicht
    gelesen wurde; jede fehlende Stelle muss an zwei Tagen fehlen."""
    today = parse_iso_date(today_iso)
    decision = classify_drop(known_count, live_count, policy)
    if not belegt and decision.mode == "apply":
        decision = DropDecision("confirm", UNBELEGT)

    if not missing:
        return ReconcileResult((), (), decision)
    if decision.mode == "apply":
        return ReconcileResult((), tuple(clear_miss_flag(j) for j in missing), decision)

    kept: list[dict[str, Any]] = []
    removed: list[dict[str, Any]] = []
    for job in missing:
        if is_confirmed_missing(job, today, policy.confirm_days):
            removed.append(clear_miss_flag(job))
        else:
            kept.append(hold_missing_job(job, today_iso))
    return ReconcileResult(tuple(kept), tuple(removed), decision)
# <<< AGY
