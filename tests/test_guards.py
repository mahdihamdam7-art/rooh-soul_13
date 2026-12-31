import unittest

from heirat_rooh.guards import enforce_host_and_source_contract


class ScriptGuardTests(unittest.TestCase):
    def test_empty_script_is_rejected(self):
        with self.assertRaises(ValueError):
            enforce_host_and_source_contract("", source_material="", duration_minutes=10)

    def test_ai_narrator_is_rejected(self):
        with self.assertRaises(ValueError):
            enforce_host_and_source_contract(
                "گوینده: هوش مصنوعی\nمتن آزمایشی",
                source_material="منبع معتبر",
                duration_minutes=10,
            )

    def test_missing_sources_adds_verification_warning(self):
        result = enforce_host_and_source_contract(
            "## متن قسمت\nاین یک متن آزمایشی برای میزبان انسانی است.",
            source_material="",
            duration_minutes=10,
        )
        self.assertIn("یادداشت راستی‌آزمایی پیش از ضبط", result)
        self.assertIn("گوینده:** میزبان انسانی", result)
        self.assertIn("برآورد اجرایی (محاسبه‌شده)", result)

    def test_supplied_sources_do_not_add_missing_source_warning(self):
        result = enforce_host_and_source_contract(
            "## متن قسمت\nاین یک متن آزمایشی است.",
            source_material="https://example.org/source",
            duration_minutes=10,
        )
        self.assertNotIn("یادداشت راستی‌آزمایی پیش از ضبط", result)


if __name__ == "__main__":
    unittest.main()
