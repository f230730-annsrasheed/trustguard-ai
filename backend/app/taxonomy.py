from dataclasses import dataclass


@dataclass(frozen=True)
class SignalDefinition:
    title: str
    description: str
    why_it_matters: str
    weight: int
    patterns: tuple[str, ...]
    actions: tuple[str, ...]


TAXONOMY: dict[str, SignalDefinition] = {
    "rapid_intimacy": SignalDefinition("Rapid intimacy", "Unusually fast affection or commitment.", "Intense closeness can reduce healthy caution before trust is earned.", 9, (r"\b(soulmate|love of my life|meant to be|marry you|can't live without you)\b", r"\b(i love you|jaan|meri jaan)\b"), ("Slow down the interaction and give trust time to develop.",)),
    "manufactured_similarity": SignalDefinition("Manufactured similarity", "Repeated claims of identical interests, history, or values.", "Mirroring can be used to manufacture trust quickly.", 5, (r"\b(me too|same here|exactly like you|we have everything in common)\b", r"\b(main bhi|bilkul same)\b"), ("Verify important shared claims over time rather than relying on similarity alone.",)),
    "isolation": SignalDefinition("Isolation or secrecy", "Pressure to hide the relationship or distrust supportive people.", "Isolation removes independent perspectives and makes pressure harder to recognize.", 9, (r"\b(don't tell|keep (this|us) secret|between us|they won't understand|avoid your (friends|family))\b", r"\b(kisi ko mat batana|ghar walon ko mat batana)\b"), ("Discuss the situation with a trusted person.",)),
    "identity_verification_avoidance": SignalDefinition("Verification avoidance", "Repeated excuses or refusal to verify identity live.", "Avoiding reasonable verification can conceal identity inconsistencies.", 11, (r"\b(can't|cannot|won't|no) (video|facetime|video call)\b", r"\b(camera (is|was) (broken|not working)|bad connection|security policy)\b", r"\b(video call (nahi|nahin)|camera kharab)\b"), ("Request a live video call and independently verify identity details.",)),
    "platform_migration": SignalDefinition("Platform migration", "A quick move to a private or less moderated channel.", "Moving channels can reduce platform safeguards and reporting options.", 5, (r"\b(move|switch|message me|chat) (to|on) (whatsapp|telegram|signal)\b", r"\b(whatsapp|telegram) (pe|par) (ao|aao)\b"), ("Keep early conversations on the original platform where reporting tools are available.",)),
    "emotional_dependency": SignalDefinition("Emotional dependency", "Guilt, jealousy, or pressure to maintain constant contact.", "Dependency pressure can make it harder to set boundaries.", 7, (r"\b(if you loved me|you never reply|only person i have|need you every day|prove your love)\b", r"\b(agar pyar|reply kyun nahi|sirf tum)\b"), ("Set communication boundaries and notice whether they are respected.",)),
    "authority_status_construction": SignalDefinition("Authority or status construction", "Prestige claims used to establish credibility.", "Status claims can substitute for independently verifiable trust.", 5, (r"\b(i am|i'm|work as) (a |an )?(doctor|surgeon|engineer|soldier|military|executive|ceo|trader|investor)\b", r"\b(wealthy|successful trader|oil rig|united nations)\b"), ("Independently verify employer, role, and location through official channels.",)),
    "scarcity_urgency": SignalDefinition("Scarcity or urgency", "Deadlines or pressure designed to prevent careful checking.", "Urgency reduces time for verification and independent advice.", 8, (r"\b(act now|right now|today only|limited (time|opportunity)|don't miss|last chance|immediately)\b", r"\b(abhi karo|jaldi karo|mauqa nikal)\b"), ("Pause; legitimate opportunities should tolerate independent review.",)),
    "investment_grooming": SignalDefinition("Investment grooming", "Gradual introduction of crypto, profits, or a special platform.", "Trust can be leveraged to steer someone toward controlled or fake investments.", 14, (r"\b(crypto|bitcoin|usdt|forex|trading platform|investment app)\b", r"\b(guaranteed profit|risk[- ]?free|mentor|teach you to trade|small deposit|returns?)\b", r"\b(profit|munafa|invest|crypto)\b"), ("Do not use unknown investment links or applications.", "Verify any platform with an independent regulator or trusted adviser.")),
    "financial_boundary_testing": SignalDefinition("Financial probing", "Questions about savings, salary, banking, or available capital.", "Probing can reveal how much financial pressure or targeting is possible.", 10, (r"\b(how much|what).*\b(salary|savings|bank|debt|credit|capital|crypto)\b", r"\b(do you have|you own).*\b(crypto|bitcoin|bank account|credit card)\b", r"\b(kitni|kitna).*(salary|saving|paisa)\b"), ("Do not share financial details, account information, or identity documents.",)),
    "inconsistency_narrative_drift": SignalDefinition("Narrative inconsistency", "Potentially contradictory personal details or chronology.", "Changing stories can indicate fabricated identity or context.", 8, (r"\b(i (said|told you).*(different|before)|actually i live|not what i said)\b", r"\b(first you said|but you said|that doesn't match)\b"), ("Write down key claims and verify them independently before relying on them.",)),
    "recovery_escalation_behaviour": SignalDefinition("Recovery manipulation", "Guilt, anger, threats, affection, or emergencies after questions.", "Escalation after a boundary is set may be an attempt to regain control.", 9, (r"\b(how dare you|don't you trust me|you hurt me|prove you care|emergency|hospital|blocked forever)\b", r"\b(bharosa nahi|tum ne hurt|emergency hai)\b"), ("Do not respond under emotional pressure; preserve relevant evidence and seek support.",)),
}

RISK_THRESHOLDS = ((75, "Critical"), (50, "High"), (25, "Medium"), (0, "Low"))
PROMPT_VERSION = "trustguard-behaviour-v1"
