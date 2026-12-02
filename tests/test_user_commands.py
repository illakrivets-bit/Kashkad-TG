import asyncio
import tempfile
import unittest
from datetime import datetime, timedelta

from user_commands import FREE, PREMIUM, GAMES, PersistentGameStore, _calc, _normal, execute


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


    def test_game_state_survives_store_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            db_path = f"{folder}/games.sqlite3"
            first = PersistentGameStore(db_path)
            expiry = datetime.now().astimezone() + timedelta(minutes=10)
            first[987] = {"kind": "guess", "answer": 12, "tries": 2, "until": expiry}

            second = PersistentGameStore(db_path)
            self.assertEqual(second[987]["kind"], "guess")
            self.assertEqual(second[987]["answer"], 12)
            self.assertEqual(second[987]["tries"], 2)
            self.assertEqual(second[987]["until"], expiry)
            second.pop(987)
            third = PersistentGameStore(db_path)
            self.assertNotIn(987, third)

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
