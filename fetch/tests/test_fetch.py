"""
Tests for fetch shell detection.

 Copyright (C) 2026 fkzys <fkzys@proton.me>
                    https://github.com/fkzys/packages/tree/main/fetch

 SPDX-License-Identifier: AGPL-3.0-or-later

 You should have received a copy of the GNU Affero General Public License
 along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

import importlib.machinery
import importlib.util
from pathlib import Path


FETCH_PATH = Path(__file__).resolve().parents[1] / "fetch"

_loader = importlib.machinery.SourceFileLoader("fetch_under_test", str(FETCH_PATH))
_spec = importlib.util.spec_from_loader(_loader.name, _loader)
fetch = importlib.util.module_from_spec(_spec)
_loader.exec_module(fetch)


def _mock_processes(monkeypatch, processes):
    def read_file(path):
        if path.startswith("/proc/") and path.endswith("/comm"):
            pid = int(path.split("/")[2])
            return processes.get(pid, (None, None))[0]
        if path.startswith("/proc/") and path.endswith("/stat"):
            pid = int(path.split("/")[2])
            comm, ppid = processes.get(pid, (None, None))
            if comm is None:
                return None
            return f"{pid} ({comm}) S {ppid} 0 0 0"
        return None

    monkeypatch.setattr(fetch, "read_file", read_file)


def test_get_shell_prefers_current_fish_over_login_shell(monkeypatch):
    monkeypatch.setattr(fetch.os, "getppid", lambda: 100)
    monkeypatch.setenv("SHELL", "/usr/bin/zsh")
    _mock_processes(monkeypatch, {100: ("fish", 1)})

    assert fetch.get_shell() == "fish"


def test_get_shell_walks_through_wrappers(monkeypatch):
    monkeypatch.setattr(fetch.os, "getppid", lambda: 100)
    _mock_processes(
        monkeypatch,
        {
            100: ("sudo", 200),
            200: ("fish", 1),
        },
    )

    assert fetch.get_shell() == "fish"


def test_get_shell_falls_back_to_shell_env(monkeypatch):
    monkeypatch.setattr(fetch.os, "getppid", lambda: 100)
    monkeypatch.setenv("SHELL", "/usr/bin/zsh")
    _mock_processes(monkeypatch, {100: ("opencode", 1)})

    assert fetch.get_shell() == "zsh"


def test_get_shell_returns_unknown_without_parent_or_shell(monkeypatch):
    monkeypatch.setattr(fetch.os, "getppid", lambda: 100)
    monkeypatch.delenv("SHELL", raising=False)
    _mock_processes(monkeypatch, {})

    assert fetch.get_shell() == "Unknown"
