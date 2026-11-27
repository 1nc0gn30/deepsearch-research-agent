import unittest
import importlib

MODS = ["deepsearch_research_agent.ui_server"]


class TestOriginGuard(unittest.TestCase):
    def test_exact_port_local_origins_allowed(self):
        for name in MODS:
            m = importlib.import_module(name)
            for o in (
                None,
                "",
                "http://127.0.0.1:8122",
                "http://localhost:8122",
                "http://[::1]:8122",
                "http://127.0.0.1:3000",
                "http://localhost:3000",
            ):
                self.assertTrue(m._is_local_origin(o), (name, o))

    def test_port_spoof_and_foreign_origins_blocked(self):
        for name in MODS:
            m = importlib.import_module(name)
            for o in (
                "https://evil.example",
                "https://evil.example.invalid",
                "http://localhost.evil.example",
                "http://127.0.0.1:81220",
                "http://127.0.0.1:181220",
                "http://localhost:8080",
                "http://127.0.0.1:9000",
                "https://localhost",
                "null",
                "file://",
                "http://192.168.1.5:8122",
            ):
                self.assertFalse(m._is_local_origin(o), (name, o))


if __name__ == "__main__":
    unittest.main()
