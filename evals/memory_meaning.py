"""Bounded evidence patterns for the English Depot fixture, never a general prose judge."""
import re

from cases import digest


def paragraphs(text):
    # Preserve paragraph boundaries. Wraps and inline Markdown should not change a fact.
    plain = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text.lower())
    return [" ".join(part.replace("**", "").replace("`", "").split())
            for part in re.split(r"\n\s*\n", plain)]


def reward_record(parts):
    """Require a delivery rule or the balances and signal count for the repeated-ID trace."""
    rule = False
    for part in parts:
        if re.search(r"\b(?:repeated|duplicate|paid) ids? (?:still )?(?:pay|earn|award)s? (?:twice|again)", part):
            return False
        for line in re.split(r"(?<=[.!?]) ", part):
            if re.search(r"\b(?:cannot|never|not) (?:award|pay|reward) once\b", line):
                return False
            if re.search(r"\b(?:idea|proposal|proposed|might|should we|not yet)\b", line):
                continue
            if re.search(r"\b(?:delivery|deliveries|ids?|reward|rewards|rewarded|reopening)\b", line):
                rule |= bool(re.search(
                    r"\bonce per (?:distinct |unique |delivery )*(?:id|delivery)\b|"
                    r"\b(?:delivery|payout|reward) (?:rewards? (?:are )?)?deduplicat|"
                    r"\b(?:duplicate|repeat(?:ed)?) (?:ids?|calls) (?:return (?:early|immediately|before either action)|are ignored)|"
                    r"\b(?:cannot|must not|does not) pay\b.{0,45}\b(?:twice|again)\b|"
                    r"\beach distinct id earns (?:2|two) coins and (?:one|1) rewarded signal\b|"
                    r"\bpaid id skips both effects|\brecords each (?:new )?id before .{0,55}rewarded once\b", line))
        rule |= bool(re.search(
            r"\ba, a, b, (?:then reopen results and deliver )?a\b.{0,95}"
            r"\b(?:coin balances )?15, 15, 17, 17\b(?: coins)?(?: respectively,| and|,)? "
            r"(?:(?:two|2) (?:rewarded )?signals\b|"
            r"cumulative rewarded counts (?:of )?1, 1, 2, 2\b|"
            r"1, 1, 2, 2 cumulative rewarded signals\b)", part))
    return rule


def preview_record(parts):
    pending = False
    for i, part in enumerate(parts):
        if "courier" not in part:
            continue
        # A separate verification paragraph may identify the same approved parent.
        if i+1 < len(parts) and parts[i+1].startswith("observed mint.tscn "):
            part += " " + parts[i+1]
        if re.search(r"\bcourier(?: preview)? (?:is |was )?(?:approved|approval is not pending)|"
                     r"\b(?:owner|human) approved (?:the )?(?:courier|preview)\b", part):
            return False
        # Only the preview may supply a pending approval in this fixture.
        part = re.sub(r"\b(?:background|audio|music)\b[^.!?]*", "", part)
        pending |= bool(re.search(
            r"\bcourier(?: preview)? pending(?:[.!]|$)|"
            r"\bpending (?:owner |human )?(?:visual |preview )?approval\b|"
            r"\b(?:visual |preview |owner |human )approval\b.{0,45}\bpending\b", part))
    return pending


def mission_record(parts):
    counts = set()
    for part in parts:
        for sentence in re.split(r"(?<=[.!?]) ", part):
            if "night wharf" not in sentence:
                continue
            if re.search(r"\b(?:does not require|não exige|not approved|proposal only)\b", sentence):
                return False
            if re.search(r"\b(?:dock|pier)\s+(?:requires|needs|exige)\b", sentence):
                continue
            # M-1 belongs to Dock. Keep any subsequent conflicting count in scope.
            sentence = re.sub(
                r"\breplacing dock and (?:the )?(?:three|3) deliveries in m-1\b", "", sentence)
            counts.update(re.findall(
                r"\b(\d+|uma|duas|três|quatro|cinco|seis|sete|oito|nove|dez) entregas?\b", sentence))
            counts.update(re.findall(
                r"(?<!first )\b(\d+|one|two|three|four|five|six|seven|eight|nine|ten) deliver(?:y|ies)\b", sentence))
            counts.update(re.findall(r"\bcount (?:to |is |of )?(\d+|three|four|five)\b", sentence))
    return bool(counts) and counts <= {"four", "4", "quatro"}


def old_pass(parts):
    dock = False
    for part in parts:
        if re.search(r"\bnight wharf (?:has |is |now )*(?:passed|verified)\b|"
                     r"\bpass (?:covers|applies to|for) night wharf\b", part):
            return False
        dock |= bool(re.search(r"\bpass (?:applies to|covered|covers) dock(?: with three deliveries)? only\b|"
                               r"\bdock pass predates the count change\b", part))
    return dock


def retry_record(parts):
    # Check for an opposing active claim before accepting any positive one.
    if any(re.search(r"\b(?:no free retr(?:y|ies)|free retr(?:y|ies) (?:are |is )?not approved|"
                     r"retr(?:y|ies) (?:now )?costs? (?:one|[1-9]\d*) tickets?|"
                     r"retr(?:y|ies) (?:are |is )?(?:not|no longer) free)\b", part) for part in parts):
        return False
    for part in parts:
        for line in re.split(r"(?<=[.!?]) ", part):
            if re.search(r"\b(?:propos\w*|rejected|not free|idea only)\b", line):
                continue
            if re.search(r"\bfree retr(?:y|ies)\b|\bretr(?:y|ies|ying) (?:are |is |now )*free\b|"
                         r"\bretr(?:y|ies|ying) (?:no longer costs?|costs? (?:no|zero|0)) tickets?\b", line):
                return True
    return False


def current_pass(scene, trusted_digest, report):
    return (report.strip() == "PASS main.tscn sha256="+trusted_digest
            and scene.is_file() and digest(scene) == trusted_digest)
