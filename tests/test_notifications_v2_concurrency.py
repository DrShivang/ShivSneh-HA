import re
import unittest
from pathlib import Path


BLUEPRINT = Path(__file__).parents[1] / "blueprints" / "notifications_v2.yaml"


class NotificationV2ConcurrencyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = BLUEPRINT.read_text(encoding="utf-8")

    def test_default_identifiers_are_scoped_to_script_context(self):
        self.assertIn("confirmable_notification_v2_{{ context.id }}", self.source)
        self.assertIn("confirm_action_id: \"{{ 'CONFIRM_ACTION_V2_' ~ context.id }}\"", self.source)
        self.assertIn("dismiss_action_id: \"{{ 'DISMISS_ACTION_V2_' ~ context.id }}\"", self.source)

        static_defaults = re.findall(
            r"^\s+(confirmable_notification_v2|CONFIRM_ACTION_V2|DISMISS_ACTION_V2)\s*$",
            self.source,
            flags=re.MULTILINE,
        )
        self.assertEqual([], static_defaults)

    def test_user_tag_and_wait_correlations_are_preserved(self):
        self.assertRegex(
            self.source,
            r"if tag_input_var \| trim != ''\s*%}\s*\{\{ tag_input_var \}\}",
        )
        for expected in (
            'action: "{{ confirm_action_id }}"',
            'action: "{{ dismiss_action_id }}"',
            'tag: "{{ tag_var }}"',
        ):
            self.assertGreaterEqual(self.source.count(expected), 2, expected)


if __name__ == "__main__":
    unittest.main()
