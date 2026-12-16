"""Kategorie c für neue Stellen aus dem Titel (Regeln von tool.py, ergänzt um deutsche/englische Stichwörter).
Bekannte Stellen behalten ihre Kategorie. Kategorien: siehe RUNBOOK Abschnitt 10."""
import importlib.util
import pathlib
import re

_spec = importlib.util.spec_from_file_location("tool", pathlib.Path(__file__).resolve().parent.parent / "tool.py")
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

# >>> AGY [2026-12-16] Erweiterte Muster für Medizin/Therapie/Labor & Recht (konsistent mit tool.py)
MED = re.compile(r"Ärzt|Arzt|ärzt|Mediziner|Apothek|Physician|Medical Doctor|Famulatur|Anästhesiologie|Intensivmedizin|Arbeitsmedizin|Medizinische\S*\s+(?:Fachkraft|Schreibkraft)", re.I)
PFL = re.compile(r"Pflege|Krankenpfleg|DGKP|FBKP|Hebamme|Nurse", re.I)
THER = re.compile(r"Psycholog|Therapeut|Physiotherap|Ergotherap|Logopäd|Diätolog|Radiolog|Labor|Biomedizin|Zahntechniker|Masseur|Therapieleitung|Operationsassistenz|Operationstechnische|OP-\s*und\s*Gipsassistenz|Gipsassistenz|Sterilisationsassistenz|\bAEMP\b", re.I)
BILD = re.compile(r"Pädagog|Lehrer|Lehrkraft|Sozialarbeit|Kindergarten|Trainer:in für|Lecturer", re.I)
FIN = re.compile(r"Finanz|Finance|Financ|Controll|Buchhalt|Bilanz|Rechnungswesen|Accountant|Accounting|Treasury|Steuer|\bTax\b|Revision|Audit|Risk|Risiko|Compliance|\bAML\b|Geldwäsch|KYC|Aufsicht|Supervis|Bank|Kredit|Credit|Versicherung|Investment|Invest|Fraud|Betrug|Personalverrechn|Payroll|Lohnverrechn|Kalkulat", re.I)
REC = re.compile(r"Jurist|Recht|\bLegal\b|\bLegislation\b|Lawyer|Counsel|Anwalt|Anwält|Anwaltschaft", re.I)
# <<< AGY
TECH = re.compile(r"\bIT\b|IT-|Informatik|Software|Developer|Entwickler|Engineer|Ingenieur|Techni|Elektro|Elektr|Mechatron|Maschinenbau|Bau(?!m)|Architekt|DevOps|Data|Daten|Cloud|SAP|Netzwerk|System|Security|Cyber|Programm|Digital|Projektleit.*Bau|Vermess|Anlagen|Energie|Instandhalt|Wartung", re.I)
SEC = re.compile(r"Sicherheitsdienst|Security Officer|Polizei|Wache|Bewachung", re.I)


def guess(t: str) -> str:
    t = t or ""
    if tool.PRAK.search(t):
        return "Praktikum & Lehre"
    if MED.search(t) and not re.search(r"Sekretariat|Assistenz|Backoffice|Controlling|technik", t, re.I):
        return "Medizin"
    if PFL.search(t) and not re.search(r"Baumpfleg|Grünanlagenpfleg|Gebäude", t, re.I):
        return "Pflege"
    if THER.search(t):
        return "Therapie & Labor"
    if BILD.search(t):
        return "Bildung & Soziales"
    if tool.is_handw(t):
        return "Handwerk & Service"
    if REC.search(t):
        return "Recht"
    if FIN.search(t):
        return "Finanz & Aufsicht"
    if SEC.search(t):
        return "Sicherheit"
    if TECH.search(t):
        return "Technik & IT"
    return "Verwaltung"
