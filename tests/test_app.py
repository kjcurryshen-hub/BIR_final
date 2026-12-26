# The start options of app.py. No model is loaded: the site starts with --preview and a server that only records its address.

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import app  # noqa: E402


class FakeServer:
    address = None

    def __init__(self, address, handler):
        FakeServer.address = address
        self.server_port = address[1]

    def __enter__(self):
        return self

    def __exit__(self, *error):
        return False

    def serve_forever(self):
        pass


class StartOptionsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        catalog = app.load_catalog()
        cls.catalog = dict(catalog, recipes=catalog["recipes"][:3])

    def start(self, *arguments, address="192.168.1.20"):
        output = io.StringIO()
        with mock.patch.object(app, "ThreadingHTTPServer", FakeServer), \
                mock.patch.object(app, "load_catalog", return_value=self.catalog), \
                mock.patch.object(app, "render_page", return_value=""), \
                mock.patch.object(app, "render_places_page", return_value=""), \
                mock.patch.object(app, "lan_address", return_value=address), \
                mock.patch.object(sys, "argv", ["app.py", "--preview", *arguments]), redirect_stdout(output):
            app.main()
        return output.getvalue()

    def test_only_this_computer_by_default(self):
        output = self.start()
        self.assertEqual(FakeServer.address, ("127.0.0.1", 8765))
        self.assertNotIn("手機", output)

    def test_lan_option_opens_the_site_for_phones(self):
        output = self.start("--lan", "--port", "8770")
        self.assertEqual(FakeServer.address, ("0.0.0.0", 8770))
        self.assertIn("http://192.168.1.20:8770", output)
        self.assertIn("找不到區域網路位址", self.start("--lan", address=None))

    def test_lan_address(self):
        address = app.lan_address()
        if address is not None:
            self.assertRegex(address, r"^\d+\.\d+\.\d+\.\d+$")


if __name__ == "__main__":
    unittest.main()
