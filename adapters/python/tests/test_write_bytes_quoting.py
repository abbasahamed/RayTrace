import pathlib
import subprocess
import tempfile
import unittest

from raytrace_adapters.evidence import ExecResult
from raytrace_adapters.e2b import E2BTransport
from raytrace_adapters.modal import ModalTransport


class _FakeE2B(E2BTransport):
    def __init__(self, cwd: pathlib.Path):
        self._cwd = cwd

    def run_host(self, command: str, *, as_root: bool = False, timeout: int = 300) -> ExecResult:
        proc = subprocess.run(
            ["sh", "-c", command],
            cwd=self._cwd,
            env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(self._cwd), "FOO": "EXPANDED"},
            capture_output=True,
            text=True,
        )
        return ExecResult(call_id="c1", command=command, exit_code=proc.returncode, stdout=proc.stdout, stderr=proc.stderr)


class _FakeModal(ModalTransport):
    def __init__(self, cwd: pathlib.Path):
        self._cwd = cwd

    def run_host(self, command: str, *, as_root: bool = False, timeout: int = 300) -> ExecResult:
        proc = subprocess.run(
            ["sh", "-c", command],
            cwd=self._cwd,
            env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": str(self._cwd), "FOO": "EXPANDED"},
            capture_output=True,
            text=True,
        )
        return ExecResult(call_id="c1", command=command, exit_code=proc.returncode, stdout=proc.stdout, stderr=proc.stderr)


class TestWriteBytesQuoting(unittest.TestCase):
    def test_write_bytes_preserves_dollar_backtick_and_quotes(self):
        for cls in (_FakeE2B, _FakeModal):
            with self.subTest(adapter=cls.__name__):
                with tempfile.TemporaryDirectory() as tmp:
                    root = pathlib.Path(tmp)
                    adapter = cls(root)
                    rel = 'sub/$FOO/`echo pwn`/a"b.txt'
                    adapter.write_bytes(rel, b"hello\x00world")
                    target = root / rel
                    self.assertTrue(target.is_file(), f"missing literal path {target}")
                    self.assertEqual(target.read_bytes(), b"hello\x00world")


if __name__ == "__main__":
    unittest.main()
