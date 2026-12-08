"""Rule-based warning indicators and contact checks (same rules as the browser fallback)."""
import re

FREE = re.compile(r"^(gmail|yahoo|hotmail|outlook|rediffmail|proton)\.", re.I)
F = re.I
RULES = [
    ("fee", 35, "hi", "Asks for money", "Genuine employers do not charge to apply, train or interview.",
     re.compile(r"(registration|training|interview|security|processing|application|kit|joining)\s*(fee|charge|payment|amount)|refundable|pay\s+(a\s+|an\s+)?(fee|deposit|amount)|send\s+money|\bdeposit\b", F)),
    ("pii", 30, "hi", "Asks for sensitive data", "ID numbers and bank details should only be shared after a verified hire.",
     re.compile(r"aadhaar|aadhar|passport|bank\s+(account|details)|card\s+number|password|\botp\b|\bssn\b|pan\s+card", F)),
    ("claim", 25, "md", "Unrealistic promises", "Very high pay, guaranteed income or no skills needed is a common lure.",
     re.compile(r"guarantee[d]?\s+(income|job|salary|placement)|no\s+(experience|skills?|qualification)\s+(needed|required)|easy\s+money|100%\s*(job|placement|guarantee)|earn\s+[^.]{0,25}\b(per|a)\s*(day|week)", F)),
    ("rush", 15, "md", "Pressure and urgency", "Rushing you leaves less time to check the offer.",
     re.compile(r"\burgent(ly)?\b|immediately|limited\s+(seats|slots|vacancies)|apply\s+now|today\s+only|\bhurry\b|last\s+chance|within\s+24\s*hours", F)),
    ("chat", 15, "md", "Chat-app contact", "Official recruiters usually use company email or a careers portal.",
     re.compile(r"whatsapp|telegram|dm\s+me", F)),
]
EMAIL = re.compile(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)")


def domain(s):
    s = (s or "").strip().lower()
    s = re.sub(r"^https?://", "", s)
    s = re.sub(r"^www\.", "", s)
    return re.split(r"[/?#]", s)[0]


def rule_analysis(text, site="", mail="", company=""):
    score, reasons, ranges, notes = 0, [], [], []
    for _id, w, sev, title, why, rx in RULES:
        found = False
        for m in rx.finditer(text):
            found = True
            ranges.append([m.start(), m.end()])
        if found:
            score += w
            reasons.append({"sev": sev, "title": title, "why": why})
    text_mail = None
    for m in EMAIL.finditer(text):
        ranges.append([m.start(), m.end()])
        text_mail = text_mail or m.group(1).lower()
    mail = (mail or "").strip().lower()
    md = mail.split("@")[1] if "@" in mail[1:] else text_mail
    sd = domain(site)
    if md and FREE.match(md):
        if company or sd:
            score += 15
            reasons.append({"sev": "md", "title": "Free email used for a company",
                            "why": "The contact uses a free email service while naming a company. Weak signal alone, since some small businesses do this."})
        else:
            score += 8
            reasons.append({"sev": "lo", "title": "Free email address", "why": "Weak signal. Check who owns the address."})
    elif md and sd:
        if md == sd or md.endswith("." + sd):
            notes.append("The email domain matches the website you entered. That is consistent, but not proof.")
        else:
            score += 25
            reasons.append({"sev": "hi", "title": "Email does not match the website",
                            "why": f"The email domain ({md}) differs from the company website ({sd})."})
    if not md or not sd:
        why = "no website or email was available." if not sd and not md else ("no website was entered." if not sd else "no email was available.")
        notes.append("Domain consistency was not checked: " + why)
    notes.append("Company registration and domain age were not verified.")
    return min(score, 100), reasons, ranges, notes
