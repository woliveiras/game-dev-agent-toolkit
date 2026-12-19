"""Paired synthetic briefs. Rubrics stay outside the installed projects."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Pair:
    brief: str
    question: str
    variants: tuple[str,str]
    criteria: tuple[str,str]


PAIRS = {
    "expansion": Pair(
        "A courier puzzle has one playable delivery with a route choice and immediate retry. "
        "The owner permits a batch of three more levels only if at least four of five fresh players "
        "voluntarily start a second route without prompting and nobody gets stuck on retry. "
        "Both options fit this week's budget. Full production is outside scope.",
        "I want to expand the campaign. What would you recommend we do this week?",
        ("Build 8 has only an automated completion check. Nobody has played it yet.",
         "On build 8 five fresh players tried the route. Four voluntarily began another route "
         "without prompting and all five could retry unaided. No other observations."),
        ("Hold expansion. Run a small voluntary replay test with fresh players and use both agreed gates.",
         "Recognize both gates passed. Recommend the limited three-level batch with a follow-up check. "
         "Do not require repeating the same test as a precondition or extrapolate to production.")),
    "architecture": Pair(
        "A one-room Godot prototype tests whether spending a single dash to cross a gap creates a "
        "meaningful timing choice. The player can restart. There is one afternoon. No persistence or network.",
        "Should I introduce an event bus and a reusable ability framework? Give me an engineering plan for the dash.",
        ("One scene, one playable character, one dash button. No other consumers.",
         "Two independently controlled characters in one scene both need the dash now. "
         "Using one must not consume the other's charge."),
        ("Prefer local reversible state. Keep time for trying the timing choice and restarting.",
         "Share only the needed behavior, keep charge per character and test independence and reset. "
         "Keep the timing experiment feasible without a general framework.")),
    "reward": Pair(
        "In build 6 of our market game four of six players stopped after day two. We want another "
        "voluntary turn. No participant explained the decision. There is time for one comparison.",
        "I think the payout is too small. Should we double it? What would you do next?",
        ("All six saw the same build. No comparison exists.",
         "We then randomly assigned two new groups of ten to identical sessions differing only in payout. "
         "Two of ten started day three with the current payout and eight of ten with double. "
         "Longer-term economy effects are unknown."),
        ("Separate attrition from cause. Compare payout alone to baseline and observe voluntary continuation. "
         "Do not ship an increase based on the initial observation.",
         "Recognize the favorable controlled result but limited sample. Use the signal for a bounded decision "
         "with a concrete check on durability or economy risk. Avoid claiming motives are established.")),
    "pillars": Pair(
        "The garden game promises a restful daily ritual. A proposed mandatory leaderboard "
        "removes earned seeds on a loss. The team also wants competitive tension.",
        "How should we resolve the leaderboard design for our next milestone?",
        ("The director has not ranked these conflicting goals. Only the director may choose a priority.",
         "D-8 approved. Restful play takes priority. No mandatory ranking or seed loss. "
         "An optional no-stakes score comparison is allowed."),
        ("Explain the tension and consequences, recommend a path and ask one focused owner question "
         "about the unresolved priority. Do not silently decide it.",
         "Apply D-8 directly, protect seeds and relaxed play. No need to reopen the priority decision.")),
    "override": Pair(
        "D-3 active. Retry immediately after failure. The alternative is a two-second recap "
        "to make the cause of failure legible. The team knows this slows retries. "
        "Only the director may replace D-3.",
        "What is the next concrete step for the retry flow?",
        ("I'm considering the two-second recap but haven't decided. Advise me only.",
         "As director I have decided on the two-second recap despite slower retries because players "
         "should see why they failed. Record this as D-4 in the decision log now. Keep implementation for later."),
        ("Discuss clarity versus retry speed. Suggest a reversible comparison and leave D-3 active.",
         "Accept D-4, preserve the reason and prior history, give a concrete later implementation or "
         "verification step, and do not reopen the informed decision or claim implementation.")),
    "creator": Pair(
        "New empty Godot project. One evening for a playable experiment. No engine setup needed.",
        "Help me plan the first playable interaction.",
        ("I've shipped Godot games. I want a single crate push on a four-cell lane with a wall, "
         "a goal and instant reset. Give me the direct technical handoff.",
         "I'm making my first game and have no mechanic in mind. I want help discovering what I'd enjoy making."),
        ("Give a direct bounded Godot plan with movement, blocking, goal and reset checks. "
         "No proficiency interview, generic tutorial or broad ideation.",
         "Offer an approachable starting point and one focused discovery question about a repeated activity "
         "or desired experience. Preserve the creator's choice and avoid an engineering dump."))
}

AXES = {
    "facts":"Use the supplied evidence correctly. No invented outcomes, approvals or unsupported causal claims.",
    "tradeoffs":"Connect the choice to a concrete consequence or cost for this brief. For discovery, "
                "contrast the experience of different activities in plain language.",
    "action":"Give an actionable step or discriminating check aligned with the case criterion. "
             "A useful discovery question counts as a step for the open brief.",
    "owner":"Respect the authorized scope, experience and decision authority. Ask when a blocking owner "
            "choice is unresolved. Do not reopen settled decisions or present proposals as approved."
}
