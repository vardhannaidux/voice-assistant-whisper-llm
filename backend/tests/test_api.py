"""API tests with Groq faked. Run from backend/: python -m unittest discover tests"""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

os.environ["DATABASE_URL"] = ""
from app import config  # noqa: E402

test_folder = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
config.DATABASE_URL = f"sqlite:///{(Path(test_folder.name) / 'test.db').as_posix()}"

import httpx  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app import groq_client  # noqa: E402
from app.main import app  # noqa: E402

api = TestClient(app)


def speak(headers, **form):
    files = {"audio": ("speech.webm", b"fake audio", "audio/webm")}
    return api.post("/api/voice", headers=headers, files=files, data=form)


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.headers = {"X-Client-Id": str(uuid4())}
        for name, value in {"transcribe": ("Hello", "English"), "generate_reply": "Hi!"}.items():
            patcher = patch.object(groq_client, name, return_value=value)
            setattr(self, name, patcher.start())
            self.addCleanup(patcher.stop)

    def test_conversation_flow(self):
        first = speak(self.headers).json()
        chat_id = first["conversation"]["id"]
        self.assertEqual([m["content"] for m in first["messages"]], ["Hello", "Hi!"])

        speak(self.headers, conversation_id=chat_id)
        sent = self.generate_reply.call_args.args[0]
        self.assertEqual([m["content"] for m in sent], ["Hello", "Hi!", "Hello"])

        url = f"/api/conversations/{chat_id}"
        self.assertEqual(len(api.get(f"{url}/messages", headers=self.headers).json()), 4)
        self.assertEqual(api.delete(url, headers=self.headers).status_code, 204)
        self.assertEqual(api.get("/api/conversations", headers=self.headers).json(), [])

    def test_other_visitors_cannot_open_a_conversation(self):
        chat_id = speak(self.headers).json()["conversation"]["id"]
        other = {"X-Client-Id": str(uuid4())}
        url = f"/api/conversations/{chat_id}"
        self.assertEqual(api.get(f"{url}/messages", headers=other).status_code, 404)
        self.assertEqual(api.delete(url, headers=other).status_code, 404)
        self.assertEqual(speak(other, conversation_id=chat_id).status_code, 404)

    def test_silence_is_not_saved(self):
        self.transcribe.return_value = ("", None)
        self.assertEqual(speak(self.headers).status_code, 422)
        self.assertEqual(api.get("/api/conversations", headers=self.headers).json(), [])

    def test_groq_error_is_reported(self):
        self.generate_reply.side_effect = groq_client.GroqError(429, "Busy")
        response = speak(self.headers)
        self.assertEqual((response.status_code, response.json()["detail"]), (429, "Busy"))

    def test_short_recording_has_a_clear_message(self):
        reply = httpx.Response(400, json={"error": {"code": "audio_too_short"}})
        with (
            patch.object(groq_client, "GROQ_API_KEY", "test"),
            patch.object(groq_client.client, "post", return_value=reply),
            self.assertRaises(groq_client.GroqError) as caught,
        ):
            groq_client.post("/audio/transcriptions")
        self.assertEqual(caught.exception.status, 422)


if __name__ == "__main__":
    unittest.main()
