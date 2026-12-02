import asyncio
import unittest

from user_commands import FREE, PREMIUM, GAMES, _calc, _normal, execute


class DummyEvent:
    chat_id = 123456


class UserCommandTests(unittest.TestCase):
    def test_command_catalog_counts(self):
        self.assertEqual(len(FREE), 59)
        self.assertEqual(len(PREMIUM), 15)

    def test_calculator_safe_arithmetic(self):
        self.assertEqual(_calc("2 + 3 * 4"), 14)
        self.assertEqual(_calc("(10 - 4) / 2"), 3)
        with self.assertRaises(ValueError):
            _calc("__import__('os').system('echo unsafe')")

    def test_normalization(self):
        self.assertEqual(_normal("  ПРИВЕТ,   МИР! "), "привет, мир")

    def test_final_round_starts_number_game(self):
        async def run():
            GAMES.clear()
            result = await execute("finalround", "", DummyEvent(), None)
            self.assertIn("число от 1 до 20", result.lower())
            self.assertEqual(GAMES[DummyEvent.chat_id]["kind"], "finalround")
            GAMES.clear()
        asyncio.run(run())

    def test_team_command_is_registered_and_splits_names(self):
        async def run():
            result = await execute("team", "Аня | Боря | Вика | Глеб", DummyEvent(), None)
            self.assertIn("Команда 1:", result)
            self.assertIn("Команда 2:", result)
            for name in ("Аня", "Боря", "Вика", "Глеб"):
                self.assertIn(name, result)
        asyncio.run(run())


if __name__ == "__main__":
    unittest.main()
