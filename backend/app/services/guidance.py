from app.taxonomy import TAXONOMY

GENERAL_LOW = (
    "No supported manipulation pattern was detected; continue using ordinary online-safety habits.",
    "Check again if secrecy, verification avoidance, financial probing, or pressure appears later.",
)

BAND_ACTIONS = {
    "Low": GENERAL_LOW,
    "Medium": (
        "Slow down and avoid acting under urgency.",
        "Verify important claims independently and request live identity verification where appropriate.",
        "Discuss concerns with a trusted person outside the conversation.",
    ),
    "High": (
        "Avoid sending money, account information, or identity documents.",
        "Independently verify identity, employer, and any financial platform.",
        "Preserve relevant evidence and seek an outside perspective.",
    ),
    "Critical": (
        "Do not transfer money, cryptocurrency, gift cards, or identity documents.",
        "Disengage from financial pressure and preserve relevant evidence safely.",
        "Contact the relevant platform, bank, or authority where appropriate.",
        "Do not confront, retaliate, dox, entrap, or conduct a risky investigation.",
    ),
}


def recommended_actions(risk_band: str, signal_types: list[str], limited_context: bool = False) -> list[str]:
    actions: list[str] = list(BAND_ACTIONS[risk_band])
    for signal_type in signal_types:
        actions.extend(TAXONOMY[signal_type].actions)
    if limited_context:
        actions.append("Limited context lowers analysis confidence; consider a longer conversation if it is safe to provide one.")
    if risk_band in {"High", "Critical"} and {"financial_boundary_testing", "investment_grooming"}.intersection(signal_types):
        actions.append("If financial information was already shared, contact your bank or relevant authority using independently verified contact details.")
    return list(dict.fromkeys(actions))[:8]
