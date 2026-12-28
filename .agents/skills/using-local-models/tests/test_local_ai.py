import base64
import contextlib
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("local_ai", ROOT / "scripts" / "local_ai.py")
ai = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ai)

MODELS = {
    "gemma4:12b-mlx": ["completion", "vision", "thinking"],
    "deepseek-coder-v2:16b": ["completion"],
    "embeddinggemma:latest": ["embedding"],
    "remote:cloud": ["completion", "vision"],
}


class Handler(BaseHTTPRequestHandler):
    calls = []

    def log_message(self, *args):
        pass

    def reply(self, data):
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/version":
            self.reply({"version": "test"})
        elif self.path == "/api/tags":
            self.reply({"models": [{"name": n, "size": 1000} for n in MODELS]})

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Handler.calls.append((self.path, data))
        if self.path == "/api/show":
            self.reply({"capabilities": MODELS[data["model"]]})
        elif self.path == "/api/chat":
            self.reply({"message": {"content": "测试回答"}, "done_reason": "stop"})
        elif self.path == "/api/embed":
            self.reply({"embeddings": [[1.0, 0.0] if "退款" in t else [0.0, 1.0] for t in data["input"]]})


class LocalAITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.old_base = ai.BASE
        ai.BASE = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        ai.BASE = cls.old_base
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        Handler.calls = []

    def tearDown(self):
        self.tmp.cleanup()

    def call(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ai.main(list(args))
        return code, out.getvalue(), err.getvalue()

    def chats(self):
        return [d for p, d in Handler.calls if p == "/api/chat"]

    def test_routes_and_images(self):
        code, out, _ = self.call("run", "code", "写一个函数")
        self.assertEqual(code, 0)
        self.assertIn("测试回答", out)
        self.assertEqual(self.chats()[-1]["model"], "deepseek-coder-v2:16b")
        self.assertNotIn("think", self.chats()[-1])

        image = self.dir / "a.png"
        image.write_bytes(b"fake-image")
        code, _, _ = self.call("run", "code", "分析截图", "--image", str(image))
        self.assertEqual(code, 0)
        chat = self.chats()[-1]
        self.assertEqual(chat["model"], "gemma4:12b-mlx")
        self.assertEqual(chat["messages"][1]["images"], [base64.b64encode(b"fake-image").decode()])
        self.assertFalse(chat["think"])

    def test_rejects_cloud_and_oversized_input(self):
        code, _, err = self.call("run", "code", "你好", "--model", "remote:cloud")
        self.assertEqual(code, 1)
        self.assertIn("不存在", err)
        code, _, err = self.call("run", "document", "长" * 10000)
        self.assertEqual(code, 1)
        self.assertIn("超过", err)
        self.assertEqual(self.chats(), [])

    def test_documents_and_search(self):
        doc = self.dir / "policy.docx"
        with zipfile.ZipFile(doc, "w") as z:
            z.writestr("word/document.xml",
                       '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                       '<w:body><w:p><w:r><w:t>退款期限为七天</w:t></w:r></w:p></w:body></w:document>')
        (self.dir / "other.md").write_text("今天天气晴朗", encoding="utf-8")
        (self.dir / ".hidden.md").write_text("退款隐藏内容", encoding="utf-8")
        self.assertEqual(ai.extract(doc), "退款期限为七天")
        code, out, _ = self.call("search", str(self.dir), "退款", "--top", "1")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)[0]["file"], "policy.docx")
        code, out, _ = self.call("search", str(self.dir), "退款", "--answer")
        self.assertEqual(code, 0)
        self.assertIn("来源", out)
        self.assertIn("退款期限为七天", self.chats()[-1]["messages"][1]["content"])

    def test_dry_run_and_doctor(self):
        code, out, _ = self.call("run", "rust", "迁移这个函数", "--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["skill"], "rust")
        self.assertEqual(self.chats(), [])
        code, out, _ = self.call("doctor")
        self.assertEqual(code, 0)
        report = json.loads(out)
        self.assertEqual(report["ollama"], "test")
        self.assertEqual(len(report["models"]), 3)

    def test_skips_unreadable_model(self):
        original = ai.api

        def failing(path, data=None, timeout=180):
            if path == "/api/show" and data["model"] == "deepseek-coder-v2:16b":
                raise ai.LocalError("broken model")
            return original(path, data, timeout)

        with mock.patch.object(ai, "api", side_effect=failing):
            code, _, err = self.call("run", "code", "写一个函数")
            self.assertEqual(code, 0)
            self.assertIn("broken model", err)
            self.assertEqual(self.chats()[-1]["model"], "gemma4:12b-mlx")
            report = ai.doctor()
            self.assertTrue(any("broken model" in g for g in report["gaps"]))

    def test_doctor_connection_failure(self):
        with mock.patch.object(ai, "api", side_effect=ai.LocalError("offline")):
            report = ai.doctor()
        self.assertIn("offline", report["gaps"])
        self.assertFalse(any("本地模型。" in g for g in report["gaps"]))

    def test_search_skips_unreadable_file(self):
        good = self.dir / "good.md"
        bad = self.dir / "bad.md"
        good.write_text("退款期限为七天", encoding="utf-8")
        bad.write_text("unreadable", encoding="utf-8")
        original = ai.extract

        def failing(path):
            if Path(path) == bad:
                raise PermissionError("permission denied")
            return original(path)

        with mock.patch.object(ai, "extract", side_effect=failing):
            code, out, err = self.call("search", str(self.dir), "退款")
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out)[0]["file"], "good.md")
            self.assertIn("permission denied", err)
            code, _, err = self.call("search", str(bad), "退款")
            self.assertEqual(code, 1)
            self.assertIn("permission denied", err)

    def test_installer(self):
        dest = self.dir / "skills"
        env = dict(__import__("os").environ, HOME=str(self.dir))

        def install(*args):
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "install.py"), "--dest", str(dest), *args],
                env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True,
            )

        target = dest / ROOT.name
        self.assertEqual(install("--dry-run").returncode, 0)
        self.assertFalse(target.exists())
        self.assertEqual(install().returncode, 0)
        self.assertTrue((target / "SKILL.md").is_file())
        self.assertEqual(install().returncode, 0)
        (target / "SKILL.md").write_text("custom", encoding="utf-8")
        self.assertEqual(install().returncode, 1)
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"), "custom")
        self.assertEqual(install("--update").returncode, 0)
        self.assertEqual((target / "SKILL.md").read_text(encoding="utf-8"),
                         (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        backups = list((self.dir / ".local" / "share" / "local-ai-skill-backups").iterdir())
        self.assertEqual(len(backups), 1)


if __name__ == "__main__":
    unittest.main()
