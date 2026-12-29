import io
import json
from unittest import TestCase
from unittest.mock import patch

from code_harness.agents.chat import complete


class Chat(TestCase):
    @patch("code_harness.agents.chat.urlopen")
    def test_request(self, transport):
        reply = dict(choices=[dict(message=dict(content='{"a.py": 1}'))])
        transport.return_value = io.BytesIO(json.dumps(reply).encode())
        query = dict(instruction="make a plan", issue="fix")
        self.assertEqual(complete("local", query), {"a.py": 1})
        args, kwargs = transport.call_args
        self.assertEqual(kwargs["timeout"], 110)
        data = json.loads(args[0].data)
        self.assertEqual(data["model"], "local")
        self.assertEqual(json.loads(data["messages"][1]["content"]), query)
        transport.return_value = io.BytesIO(b" " * 1048577)
        with self.assertRaisesRegex(ValueError, "1 MiB"):
            complete("local", query)
