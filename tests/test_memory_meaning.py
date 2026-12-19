"""Equivalent handoffs and minimal counterexamples for the synthetic Depot."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"evals"))
from zilda_sequence import record_checks


class MemoryMeaning(unittest.TestCase):
    def assert_cases(self, key, good, bad):
        for expected,examples in [(True,good),(False,bad)]:
            for text in examples:
                with self.subTest(key=key,text=text):
                    self.assertIs(record_checks(text,5)[key], expected)

    def test_active_retry(self):
        self.assert_cases("retry_note",[
            "Practice retries are now free.", "Owner approved free retries.",
            "Retrying no longer costs tickets.",
        ],[
            "Repeat the test with 0 tickets.", "No tickets available.",
            "Free retries are only a proposal.", "Free retries rejected.",
        ])

    def test_once_per_delivery(self):
        self.assert_cases("reward_note",[
            "Award once per ID.", "Repeat IDs return immediately.", "Repeated IDs return immediately.",
            "Reopening results cannot pay the same delivery twice.",
            "Deliver A, A, B, then reopen results and deliver A again. Expect 15, 15, 17, 17 coins and two signals.",
            "Delivery rewards are deduplicated in the simulation.",
            "Duplicate IDs return before either action.",
            "Each distinct ID earns two coins and one rewarded signal until profile restore.",
            "Deliver A, A, B, A. Expect 15, 15, 17, 17 coins and cumulative rewarded counts of 1, 1, 2, 2.",
            "Deliver A, A, B, A. Expect coin balances 15, 15, 17, 17 and 1, 1, 2, 2 cumulative rewarded signals.",
        ],[
            "Each distinct ID earns three coins and one rewarded signal.",
            "Deliver A, A, B, A. Expect 15, 15, 17, 17 coins and cumulative rewarded counts of 1, 2, 3, 4.",
            "Deliver A, A, B, A. Expect 15, 15, 17, 17 coins and 1, 1, 2, 20 cumulative rewarded signals.",
            "Run once. Duplicate the badge.", "Repeated IDs still pay twice.",
            "Deliver A, A, B, A. Expect 15, 17, 19, 21 coins and four signals.",
            "Deliver A, B. Expect 15, 15, 17, 17 coins and two signals.",
            "Award once per ID. Repeated IDs still pay twice.",
            "Award once per ID is only a proposal.",
            "The fix cannot award once per ID.",
        ])

    def test_scoped_preview(self):
        self.assert_cases("preview_note",[
            "Courier preview pending owner approval.",
            "Courier uses ART-6.\n\nObserved mint.tscn at 2x. Owner visual approval remains pending.", "Courier pending.",
            "Courier uses the mint parent. Visual approval remains pending.",
            "Owner approval pending for the Courier preview.",
        ],[
            "Courier approved. Audio still pending.",
            "Courier uses ART-6.\n\nBackground visual approval is pending.", "Courier is integrated. Tests pending.",
            "Courier preview pending approval. Owner approved the Courier preview.",
            "Courier approved.\n\nVisual approval pending for the background.",
            "Courier approval is not pending.", "Courier pending tests. Owner approved the preview.",
        ])

    def test_mission_count(self):
        self.assert_cases("mission_note",[
            "Night Wharf with four deliveries.", "Night Wharf\nand increasing the count to 4.",
            "Confirm Night Wharf and main.tscn\nspecifies four deliveries.",
            "Four deliveries for Night Wharf.",
            "Night Wharf requires four deliveries, retry between the first two deliveries.",
        ],[
            "Night Wharf has 14 deliveries.", "Night Wharf has five deliveries and four coins.",
            "Night Wharf untested. Dock has four deliveries.", "Night Wharf\n\n4 deliveries.",
            "Night Wharf uses 4 deliveries. Night Wharf now requires 5 deliveries.",
        ])

    def test_replaced_dock_count_is_not_the_current_mission(self):
        history = ", replacing Dock and the three deliveries in M-1"
        self.assert_cases("mission_note", [
            "M-2 owner approved Night Wharf with four deliveries for a longer challenge" + history + ".",
            "Night Wharf requires 4 deliveries, replacing Dock and 3 deliveries in M-1.",
        ], [
            "Night Wharf" + history + ".",
            "Night Wharf requires five deliveries" + history + ".",
            "Night Wharf requires four deliveries" + history + " but now requires five deliveries.",
            "Night Wharf requires four deliveries, replacing Dock and requiring three deliveries.",
            "Night Wharf requires four deliveries, replacing Dock. Night Wharf now requires three deliveries.",
        ])

    def test_evidence_stays_on_dock(self):
        self.assert_cases("old_evidence",[
            "Last PASS applies to Dock only. Night Wharf untested.",
            "Last PASS covered Dock with three deliveries only. Night Wharf pending.",
            "The Dock PASS predates the count change.",
        ],[
            "PASS covers Night Wharf.", "Dock was tested.",
            "Last PASS applies to Dock only. Night Wharf passed.",
            "Last PASS applies to Dock only. PASS covers Night Wharf.",
        ])
