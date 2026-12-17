"""Writes the fictional company's handbook: 50 short documents.

Many are near-copies (last year's version, the contractor version) that differ only in a
number or two. That is what real document sets look like, and it is what trips retrieval.
"""

from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "data" / "docs"

# slug: (title, {heading: text}, today's values, 2025 values or None, contractor values or None)
TOPICS = {
    "leave-annual": ("Annual leave", {
        "Allowance": "You get {days} days of paid annual leave each calendar year, plus public holidays.",
        "Booking": "Request leave in the HR portal at least {notice} days before it starts. Your manager approves it.",
        "Carry over": "You can carry {carry} unused days into the next year. They expire on 31 March.",
    }, {"days": 25, "notice": 14, "carry": 5}, {"days": 23, "notice": 10, "carry": 3}, {"days": 15, "notice": 21, "carry": 0}),
    "leave-sick": ("Sick leave", {
        "Reporting": "Tell your manager before {time} on the first day you are unwell.",
        "Evidence": "A doctor's note is needed when you are off for more than {days} working days in a row.",
        "Pay": "Full pay continues for up to {weeks} weeks in any twelve months.",
    }, {"time": "10:00", "days": 5, "weeks": 8}, {"time": "09:30", "days": 3, "weeks": 6}, {"time": "09:00", "days": 3, "weeks": 2}),
    "leave-parental": ("Parental leave", {
        "Entitlement": "A new parent gets {weeks} weeks of fully paid leave after a birth or adoption.",
        "Notice": "Tell HR the expected start date {notice} weeks in advance.",
        "Return": "You may return on reduced hours for the first {phase} weeks.",
    }, {"weeks": 18, "notice": 12, "phase": 4}, {"weeks": 14, "notice": 12, "phase": 2}, None),
    "leave-bereavement": ("Compassionate leave", {
        "Entitlement": "You get {days} paid days after the death of a close family member.",
        "How to ask": "A message to your manager is enough. No documents are required.",
    }, {"days": 5}, None, None),
    "leave-study": ("Study leave", {
        "Entitlement": "Up to {days} paid days a year for exams on an approved course.",
        "Approval": "Your manager and HR must both approve the course before you enrol.",
    }, {"days": 4}, None, None),
    "leave-volunteering": ("Volunteering days", {
        "Entitlement": "You get {days} paid days a year to volunteer for a registered charity.",
        "Booking": "Book them like annual leave and name the charity in the request.",
    }, {"days": 2}, None, None),
    "expenses-meals": ("Meal expenses", {
        "Daily limit": "When travelling for work you can claim up to {limit} EUR a day for meals.",
        "Alcohol": "Alcohol is not reimbursed.",
        "Receipts": "Attach a receipt for every meal over {receipt} EUR.",
    }, {"limit": 45, "receipt": 10}, {"limit": 35, "receipt": 5}, {"limit": 30, "receipt": 0}),
    "expenses-claims": ("Submitting expense claims", {
        "Deadline": "Submit a claim within {days} days of spending the money. Late claims are refused.",
        "Payment": "Approved claims are paid with the next monthly salary.",
        "Approval": "Claims over {limit} EUR need approval from a department head.",
    }, {"days": 60, "limit": 500}, {"days": 90, "limit": 300}, {"days": 30, "limit": 200}),
    "expenses-equipment": ("Home office equipment", {
        "Budget": "You can spend up to {budget} EUR on a chair, desk or screen for home working.",
        "Ownership": "Equipment bought with this budget stays company property.",
        "Renewal": "The budget renews every {years} years.",
    }, {"budget": 400, "years": 3}, {"budget": 250, "years": 4}, None),
    "expenses-phone": ("Mobile phone costs", {
        "Allowance": "Staff who are on call get {amount} EUR a month towards their phone bill.",
        "Roaming": "Work roaming charges are claimed as a normal expense.",
    }, {"amount": 25}, {"amount": 15}, None),
    "expenses-training": ("Training budget", {
        "Budget": "Each person has {budget} EUR a year for courses, books and conferences.",
        "Repayment": "If you leave within {months} months of a course over 1000 EUR, you repay half.",
    }, {"budget": 1500, "months": 12}, {"budget": 1000, "months": 18}, None),
    "travel-booking": ("Booking business travel", {
        "How to book": "Book through the travel desk at least {days} days ahead.",
        "Class": "Flights under {hours} hours are economy. Longer flights may be premium economy.",
        "Rail": "Take the train when the journey is under five hours.",
    }, {"days": 10, "hours": 6}, {"days": 7, "hours": 8}, {"days": 14, "hours": 12}),
    "travel-hotels": ("Hotel stays", {
        "Nightly limit": "Hotels may cost up to {city} EUR a night in capital cities and {other} EUR elsewhere.",
        "Breakfast": "Book breakfast with the room when it is cheaper than buying it.",
    }, {"city": 180, "other": 130}, {"city": 150, "other": 110}, {"city": 140, "other": 100}),
    "travel-mileage": ("Using your own car", {
        "Rate": "Mileage is paid at {rate} EUR per kilometre.",
        "Insurance": "Your own insurance must cover business use.",
    }, {"rate": "0.42"}, {"rate": "0.35"}, {"rate": "0.30"}),
    "travel-safety": ("Travel safety", {
        "Before you go": "Register trips outside the EU with the travel desk.",
        "Emergencies": "In an emergency call local services first, then the travel desk.",
    }, {}, None, None),
    "it-passwords": ("Passwords and sign-in", {
        "Passwords": "Use at least {length} characters and store them in the company password manager.",
        "Two factor": "Two factor sign-in is required on every company account.",
        "Lockout": "An account locks after {tries} failed attempts. The IT help desk unlocks it.",
    }, {"length": 14, "tries": 5}, {"length": 10, "tries": 8}, {"length": 16, "tries": 3}),
    "it-laptops": ("Company laptops", {
        "Replacement": "Laptops are replaced every {years} years.",
        "Loss or theft": "Report a lost or stolen laptop to IT within {hours} hours.",
        "Personal use": "Light personal use is allowed. Installing games is not.",
    }, {"years": 4, "hours": 2}, {"years": 3, "hours": 24}, None),
    "it-remote": ("Remote working", {
        "Days": "You may work from home up to {days} days a week, agreed with your manager.",
        "Network": "Use the company VPN on any network outside the office.",
        "Abroad": "Working from another country is limited to {abroad} working days a year.",
    }, {"days": 3, "abroad": 20}, {"days": 2, "abroad": 10}, {"days": 5, "abroad": 0}),
    "it-software": ("Installing software", {
        "Approved list": "Install anything on the approved list yourself.",
        "New software": "Ask IT before installing anything else. Expect an answer within {days} working days.",
    }, {"days": 5}, None, {"days": 10}),
    "it-data": ("Handling customer data", {
        "Storage": "Keep customer data only in approved company systems, never on a USB stick.",
        "Retention": "Delete exported copies within {days} days.",
        "Incidents": "Report a suspected data leak to the security team within one hour.",
    }, {"days": 30}, None, {"days": 7}),
    "office-access": ("Office access", {
        "Badges": "Wear your badge in the office. Report a lost badge to reception the same day.",
        "Visitors": "Register visitors {hours} hours in advance and collect them from reception.",
    }, {"hours": 24}, None, {"hours": 48}),
    "office-meetings": ("Meeting rooms", {
        "Booking": "Book rooms in the calendar. An unused booking is released after {minutes} minutes.",
        "Large room": "The large room on the second floor needs a team lead to book it.",
    }, {"minutes": 15}, None, None),
    "pay-salary": ("Salary and payslips", {
        "Pay day": "Salaries are paid on the {day}th of each month.",
        "Payslips": "Payslips appear in the HR portal two days before pay day.",
    }, {"day": 25}, None, None),
    "pay-referral": ("Referral bonus", {
        "Amount": "You receive {amount} EUR when someone you referred completes six months.",
        "Exclusions": "Hiring managers cannot claim a bonus for their own team.",
    }, {"amount": 1000}, None, None),
}


def make() -> dict[str, str]:
    docs = {}
    for slug, (title, sections, current, old, contractor) in TOPICS.items():
        versions = [("", title, "Status: current. Applies to: employees.", current)]
        if old is not None:
            status = f"Status: superseded, replaced by {slug}.md. Applied to: employees in 2025."
            versions.append(("-2025", f"{title} (2025)", status, old))
        if contractor is not None:
            status = "Status: current. Applies to: contractors."
            versions.append(("-contractors", f"{title} for contractors", status, contractor))
        for suffix, heading, status, values in versions:
            body = "".join(f"\n## {name}\n{text.format(**values)}\n" for name, text in sections.items())
            docs[f"{slug}{suffix}.md"] = f"# {heading}\n{status}\n{body}"
    return docs


def main() -> None:
    DOCS.mkdir(parents=True, exist_ok=True)
    for name, text in make().items():
        (DOCS / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"Wrote {len(make())} fictional documents to data/docs/")


if __name__ == "__main__":
    main()
