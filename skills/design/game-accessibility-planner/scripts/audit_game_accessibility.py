#!/usr/bin/env python3
"""audit_game_accessibility.py

Deterministic, standard-library-only verifier for game accessibility plans.
Implements the blocker checks of references/game-accessibility-rubric.md.

Audits a plan target (Markdown file or directory of Markdown files) for:

  * UTF-8 BOM and unreadable / non-UTF-8 input
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * missing input remapping coverage, conflict handling, presets, persistence
  * missing subtitle speaker labels, direction cues, adjustability, non-speech captions
  * missing redundant feedback (color paired with shape/icon/pattern/text) and channels
  * missing motion controls (camera shake, intensity controls, saved preferences)
  * missing optional assistance options and defaults
  * missing accessibility test plan (tasks, devices, settings, observations)
  * missing non-compliance boundary and forbidden compliance claims

CLI: python audit_game_accessibility.py <target.md> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op because
the audit never writes. Python 3.10+, stdlib imports only, no network.
"""

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
FORBIDDEN_CLAIM_RE = re.compile(
    r"(?i)\b(certified\s+compliant|guarantee\w*\s+compliance|wcag\s+conformance|epilepsy[- ]safe|fully\s+compliant)\b"
)
HAPTIC_RE = re.compile(r"(?i)\bhaptics?\b|\brumble\b")
HAPTIC_CAVEAT_RE = re.compile(
    r"(?i)haptic\w*[^\n]{0,120}(platform|support\w*|unverified|capabilit)|"
    r"(platform|support\w*|unverified|capabilit\w*)[^\n]{0,120}haptic\w*"
)
OPEN_QUESTIONS_RE = re.compile(
    r"(?i)(open\s+questions?|assumptions?|verification\s+gaps?|unsupported\s+platform|remain\s+unverified)"
)

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)\b(platform|keyboard|mouse|gamepad|controller|touch|mobile|console)\b",
     "missing-platform-input-inventory",
     "no platform or supported input-device inventory"),
    (r"(?i)\b(remap\w*|rebind\w*)\b",
     "missing-input-remapping",
     "no input remapping or rebinding plan"),
    (r"(?i)\b(every|all)\s+(gameplay\s+)?actions?\b",
     "missing-all-action-coverage",
     "no statement that every gameplay action is remappable"),
    (r"(?i)\bconflict\w*\s+(warnings?|resolution|handling|detection|prompts?)\b",
     "missing-remap-conflict-handling",
     "no remap conflict warning or resolution behavior"),
    (r"(?i)\bhold\s*(?:/|or)\s*toggle\b|\btoggle\s+(option|mode|behavior)\b",
     "missing-hold-toggle-options",
     "no hold or toggle choice for sustained actions and prompts"),
    (r"(?i)(one-handed|alternative\s+preset|remap\w*\s+preset|controller\s+preset)",
     "missing-input-preset",
     "no one-handed or alternative input preset"),
    (r"(?i)(persist\w*|sav\w*|remember\w*)[^\n]{0,40}\b(bindings?|remaps?|preferences?)\b|"
     r"\b(bindings?|remaps?)\b[^\n]{0,40}(persist\w*|sav\w*|remember\w*)",
     "missing-persistent-bindings",
     "no persistence of remapped bindings or preferences"),
    (r"(?i)\b(subtitles?|captions?)\b",
     "missing-subtitles",
     "no subtitle or caption plan"),
    (r"(?i)\bspeaker\s+labels?\b",
     "missing-speaker-labels",
     "no speaker labels for dialogue subtitles"),
    (r"(?i)(directional\s+(?:arrows?|cues?|indicators?)|off-screen\s+(?:indicators?|direction|arrows?|cues?)|"
     r"sound\s+origin[^\n]{0,40}(arrow|cue|indicator)|direction(?:al)?\s+cues?)",
     "missing-direction-cues",
     "no directional or off-screen cues for audio"),
    (r"(?i)(adjustable\s+(?:size|text|subtitle)|subtitle[^\n]{0,80}(?:size|background|contrast|opacity)|"
     r"caption[^\n]{0,80}(?:size|background|contrast|opacity)|size\s+(?:and|&)\s+(?:background|contrast|opacity))",
     "missing-subtitle-adjustability",
     "no adjustable subtitle size, background, or contrast"),
    (r"(?i)(non[- ]speech|grunts?|unknown\s+audio|audio[\s-]+only|sound\s+cues?|caption\s+review)",
     "missing-non-speech-captioning",
     "no non-speech audio captioning or unknown-audio review"),
    (r"(?i)(color|colour)[^\n]{0,100}(shape|icon|pattern|text\s+label)|"
     r"(shape|icon|pattern|text\s+label)[^\n]{0,100}(color|colour)",
     "missing-redundant-feedback",
     "no redundant cue pairing color with shape, icon, pattern, or text label"),
    (r"(?i)(mono\s+audio|volume\s+(?:channels?|sliders?|controls?)|haptic\w*|audio[^\n]{0,60}visual)",
     "missing-multi-channel-feedback",
     "no redundant audio/visual/haptic feedback channel"),
    (r"(?i)camera[\s-]+shake",
     "missing-motion-camera-shake",
     "no camera-shake motion option"),
    (r"(?i)(?:camera[\s-]+shake|field[\s-]+of[\s-]+view|head[\s-]+bob|flash\w*|blur)"
     r"[^\n]{0,80}(?:slider|toggle|intensity|reduc\w*|option|control)",
     "missing-motion-intensity-controls",
     "no adjustable control for camera shake, FOV, head bob, flash, or blur"),
    (r"(?i)(sav\w*|persist\w*)\s+(?:[\w-]+\s+){0,3}preferences?",
     "missing-motion-saved-preferences",
     "no saving of motion or accessibility preferences"),
    (r"(?i)\b(assist\w*|assistance)\b",
     "missing-assistance-options",
     "no difficulty or assistance options"),
    (r"(?i)(optional|default\w*\s+(?:to\s+)?(?:off|standard|unchanged)|off\s+by\s+default|"
     r"without\s+(?:erasing|removing|replacing)\s+(?:the\s+)?(?:core\s+)?challenge)",
     "missing-optional-assistance-default",
     "assistance options are not stated as optional or default-preserving"),
    (r"(?i)(aim\s+assist|auto[- ]aim|damage\s+reduc\w*|slow[- ]time|retry\s+option|"
     r"assisted\s+(?:aim|mode)|hold\s+or\s+toggle\s+prompts?)",
     "missing-concrete-assistance",
     "no concrete assistance setting such as aim assist, damage reduction, or retry"),
    (r"(?i)(test(?:ing)?\s+(?:plan|matrix|pass)|playtest)",
     "missing-testing-plan",
     "no accessibility testing plan or test matrix"),
    (r"(?i)(tasks?[^\n]{0,120}(devices?|platforms?|input)|(devices?|platforms?)[^\n]{0,120}(settings?|tasks?))",
     "missing-test-matrix-coverage",
     "test plan does not cover tasks across devices and settings"),
    (r"(?i)(observ\w*|record\s+(?:where|failures?|notes?)|note\s+failures?|findings?)",
     "missing-test-observations",
     "test plan has no observation or finding-recording rule"),
    (r"(?i)(not\s+(?:a\s+)?compliance\s+certification|not\s+(?:a\s+)?(?:legal\s+)?compliance\s+claim|"
     r"not\s+claim\s+(?:legal\s+)?compliance|not\s+certif\w*\s+complian\w*|no\s+legal\s+compliance\s+claim)",
     "missing-compliance-boundary",
     "no explicit non-compliance-certification boundary statement"),
]
COMPILED_CHECKS = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str, severity: str = "BLOCKER") -> Dict[str, Any]:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": severity,
        "blocker": severity == "BLOCKER",
    }


def audit_text(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(_finding(
                filename, lineno, "placeholder",
                f"unresolved placeholder '{placeholder.group(0)}'",
            ))
        claim = FORBIDDEN_CLAIM_RE.search(line)
        if claim:
            findings.append(_finding(
                filename, lineno, "forbidden-compliance-claim",
                f"unsupported compliance claim '{claim.group(0)}'",
            ))

    for pattern, check, detail in COMPILED_CHECKS:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))

    if HAPTIC_RE.search(text) and not HAPTIC_CAVEAT_RE.search(text):
        findings.append(_finding(
            filename, 1, "unverified-haptic-caveat",
            "haptics mentioned without platform-support or unverified caveat",
            severity="WARN",
        ))
    if not OPEN_QUESTIONS_RE.search(text):
        findings.append(_finding(
            filename, 1, "missing-open-questions",
            "no open questions, assumptions, or verification gaps recorded",
            severity="WARN",
        ))
    return findings


def read_text_and_bom(path: str) -> Tuple[Optional[str], bool, Optional[str]]:
    """Return (text, had_bom, error_message)."""
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        return None, False, f"could not read file: {exc}"
    had_bom = raw.startswith(b"\xef\xbb\xbf")
    if had_bom:
        raw = raw[3:]
    try:
        return raw.decode("utf-8"), had_bom, None
    except UnicodeDecodeError as exc:
        return None, had_bom, f"invalid UTF-8 decoding: {exc}"


def audit_path(path: str) -> Tuple[List[Dict[str, Any]], int]:
    findings: List[Dict[str, Any]] = []
    files_audited = 0

    def audit_one(full_path: str) -> None:
        nonlocal files_audited
        text, had_bom, error = read_text_and_bom(full_path)
        if had_bom:
            findings.append(_finding(full_path, 1, "utf8-bom", "file contains a UTF-8 BOM; must be UTF-8 without BOM"))
        if error is not None or text is None:
            findings.append(_finding(full_path, 1, "unreadable-file", error or "could not read file"))
            return
        files_audited += 1
        findings.extend(audit_text(text, full_path))

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no Markdown accessibility plan files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if os.path.isfile(full):
                audit_one(full)
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing", f"target does not exist: {path}"))
            return findings, 0
        audit_one(path)
    return findings, files_audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    warnings = [item for item in findings if not item.get("blocker")]
    out = [
        "GAME ACCESSIBILITY PLAN AUDIT - audit_game_accessibility.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        out.append(f"RESULT: FAIL - {len(blockers)} blocker(s), {len(warnings)} advisory warning(s)")
    else:
        out.append(f"RESULT: PASS - no blockers found, {len(warnings)} advisory warning(s)")
    out.append("")
    if blockers:
        out.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            out.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} - {finding['detail']}"
            )
    else:
        out.append("No blockers found. PASS.")
    out.append("")
    if warnings:
        out.append("Advisory warnings:")
        for number, finding in enumerate(warnings, 1):
            out.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} - {finding['detail']}"
            )
        out.append("")
    return "\n".join(out)


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    warnings = [item for item in findings if not item.get("blocker")]
    payload = {
        "tool": "audit_game_accessibility.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(warnings),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=True)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_game_accessibility.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
