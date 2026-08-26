import re
import unittest
from pathlib import Path


BLUEPRINT = Path(__file__).parents[1] / "blueprints" / "notifications_v2.yaml"


class NotificationV2ConcurrencyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = BLUEPRINT.read_text(encoding="utf-8")

    def test_runtime_identifiers_are_created_inside_the_sequence(self):
        sequence_variables = """sequence:
  - variables:
      tag_var: >-
        {% if tag_input_var | trim != '' %}
          {{ tag_input_var }}
        {% else %}
          confirmable_notification_v2_{{ context.id }}
        {% endif %}
      confirm_action_id: \"{{ 'CONFIRM_ACTION_V2_' ~ context.id }}\"
      dismiss_action_id: \"{{ 'DISMISS_ACTION_V2_' ~ context.id }}\"
"""
        self.assertIn(sequence_variables, self.source)

        top_level_variables = self.source.split("sequence:", 1)[0]
        self.assertNotIn("context.id", top_level_variables)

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
