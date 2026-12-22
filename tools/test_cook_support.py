import multiprocessing
import tempfile
import time
import unittest
from pathlib import Path

import cook_support


def hold(path, entered, release):
    with cook_support.FileLock(Path(path)):
        entered.set()
        release.wait(20)


class CookSupportTest(unittest.TestCase):
    def test_a_second_process_waits_for_the_lock(self):
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "receipts/cook.lock"
            entered, release = multiprocessing.Event(), multiprocessing.Event()
            process = multiprocessing.Process(target=hold, args=(str(path), entered, release))
            process.start()
            try:
                self.assertTrue(entered.wait(20))
                waiting = multiprocessing.Event()
                second = multiprocessing.Process(target=hold, args=(str(path), waiting, release))
                second.start()
                time.sleep(0.5)
                self.assertFalse(waiting.is_set())
                release.set()
                self.assertTrue(waiting.wait(20))
                second.join(20)
            finally:
                release.set()
                process.join(20)

    def test_a_windows_program_without_its_runtime_is_explained(self):
        for code in (0xC0000139, 0xC0000139 - (1 << 32), 0xC0000135):
            self.assertIn("MSYS2 UCRT64", cook_support.exit_problem("cook.exe", code))
        self.assertEqual(cook_support.exit_problem("cook", 0), "")
        self.assertEqual(cook_support.cook_failure("2 of 3 surfaces failed to cook", "cook", 1),
                         "2 of 3 surfaces failed to cook: cook exited with status 1")


if __name__ == "__main__":
    unittest.main()
