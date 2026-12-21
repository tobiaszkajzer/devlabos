import hashlib
import importlib.machinery
import importlib.util
import os
import subprocess
import tempfile
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "config/includes.chroot/usr/local/bin/devlabos-update"
loader = importlib.machinery.SourceFileLoader("devlabos_update", str(SCRIPT))
spec = importlib.util.spec_from_loader(loader.name, loader)
updater = importlib.util.module_from_spec(spec)
loader.exec_module(updater)


class UpdaterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.release_file = Path(self.tmp.name) / "devlabos-release"
        self.release_file.write_text('NAME="DevLabOS"\nVERSION="1.0"\n', encoding="utf-8")
        self.local = {"VERSION": "1.0"}
        self.data = b"example patch"
        self.digest = hashlib.sha256(self.data).hexdigest()
        self.manifest = {
            "latest_version": "1.1",
            "releases": [{
                "version": "1.1",
                "patch_deb_url": "https://example.org/patch.deb",
                "patch_sha256": self.digest,
            }],
        }

    def test_equivalent_versions_do_not_trigger_update(self):
        self.assertEqual(updater.parse_version("1.0"), updater.parse_version("1.0.0"))
        with patch.object(updater, "run_privileged_script", return_value=0) as run, \
             patch.object(updater, "download_file") as download, \
             patch.object(updater.shutil, "which", return_value=None):
            updater.perform_update({"latest_version": "1.0.0", "releases": [{"version": "1.0.0"}]}, self.local)
        download.assert_not_called()
        self.assertNotIn("sed -i", run.call_args.args[0])

    def test_rejects_missing_patch_or_checksum_before_privileged_operations(self):
        cases = [
            {"latest_version": "1.1", "releases": []},
            {"latest_version": "1.1", "releases": [{"version": "1.1", "patch_deb_url": "https://example.org/a.deb"}]},
            {"latest_version": "1.1;invalid", "releases": []},
        ]
        with patch.object(updater, "RELEASE_FILE", str(self.release_file)), \
             patch.object(updater, "run_privileged_script") as run, \
             patch.object(updater, "download_file") as download:
            for manifest in cases:
                with self.subTest(manifest=manifest), self.assertRaises((ValueError, RuntimeError)):
                    updater.perform_update(manifest, self.local)
        run.assert_not_called()
        download.assert_not_called()
        self.assertIn('VERSION="1.0"', self.release_file.read_text())

    def test_mismatch_prevents_installation(self):
        def download(_url, path):
            Path(path).write_bytes(b"unexpected data")

        with patch.object(updater, "RELEASE_FILE", str(self.release_file)), \
             patch.object(updater, "download_file", side_effect=download), \
             patch.object(updater, "run_privileged_script") as run:
            with self.assertRaisesRegex(RuntimeError, "SHA256"):
                updater.perform_update(self.manifest, self.local)
        run.assert_not_called()
        self.assertIn('VERSION="1.0"', self.release_file.read_text())

    def test_valid_patch_is_installed_before_version_change_and_cleaned(self):
        paths = []

        def download(_url, path):
            paths.append(Path(path))
            paths[-1].write_bytes(self.data)

        def run(script, **_kwargs):
            self.assertTrue(paths[0].exists())
            self.assertIn("apt-get install -y", script)
            self.assertLess(script.index("apt-get install -y"), script.index("sed -i"))
            self.assertNotIn("|| true", script)
            return 0

        with patch.object(updater, "RELEASE_FILE", str(self.release_file)), \
             patch.object(updater, "download_file", side_effect=download), \
             patch.object(updater, "run_privileged_script", side_effect=run):
            updater.perform_update(self.manifest, self.local)
        self.assertFalse(paths[0].exists())

    def test_failing_privileged_operation_is_reported(self):
        def download(_url, path):
            Path(path).write_bytes(self.data)

        with patch.object(updater, "RELEASE_FILE", str(self.release_file)), \
             patch.object(updater, "download_file", side_effect=download), \
             patch.object(updater, "run_privileged_script", return_value=1):
            with self.assertRaisesRegex(RuntimeError, "kodem błędu 1"):
                updater.perform_update(self.manifest, self.local)
        self.assertIn('VERSION="1.0"', self.release_file.read_text())

    def test_checksum_is_mandatory(self):
        path = Path(self.tmp.name) / "patch.deb"
        path.write_bytes(self.data)
        for invalid in ("", "not-a-checksum"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                updater.verify_sha256(path, invalid)
        self.assertTrue(updater.verify_sha256(path, self.digest))

    def test_manifest_validation_and_network_failure(self):
        invalid = [None, {}, {"latest_version": "v1.1", "releases": []},
                   {"latest_version": "1.1", "releases": []},
                   {"latest_version": "1.1", "releases": [{"version": "1.1", "patch_deb_url": "https://example.org/a.deb"}]}]
        for manifest in invalid:
            with self.subTest(manifest=manifest), self.assertRaises(ValueError):
                updater.validate_manifest(manifest)
        with patch.object(updater, "fetch_json", side_effect=urllib.error.URLError("offline")) as fetch:
            with self.assertRaisesRegex(RuntimeError, "manifestu OTA"):
                updater.fetch_manifest()
            self.assertEqual(fetch.call_count, 1)

    def test_manifest_without_patch_is_not_announced_as_available(self):
        data = {"latest_version": "1.1", "releases": [{"version": "1.1", "patch_deb_url": "", "patch_sha256": ""}]}
        with patch.object(updater, "fetch_manifest", return_value=(data, "manifest")), \
             patch.object(updater, "read_local_release", return_value={"NAME": "DevLabOS", "VERSION": "1.0", "CODENAME": "Vanguard"}):
            with self.assertRaisesRegex(RuntimeError, "nie opublikowano"):
                updater.cmd_check()

    def test_download_failure_stops_before_privileged_operations(self):
        with patch.object(updater, "RELEASE_FILE", str(self.release_file)), \
             patch.object(updater, "download_file", side_effect=urllib.error.URLError("offline")), \
             patch.object(updater, "run_privileged_script") as run:
            with self.assertRaises(urllib.error.URLError):
                updater.perform_update(self.manifest, self.local)
        run.assert_not_called()
        self.assertIn('VERSION="1.0"', self.release_file.read_text())

    def test_version_changes_only_after_successful_install(self):
        apt = Path(self.tmp.name) / "apt-get"
        apt.write_text('#!/bin/sh\n[ "$1" != install ] || [ "$FAIL_INSTALL" = 0 ]\n', encoding="utf-8")
        apt.chmod(0o755)
        env = {**os.environ, "PATH": f"{self.tmp.name}:/usr/bin:/bin", "FAIL_INSTALL": "1"}

        def download(_url, path):
            Path(path).write_bytes(self.data)

        def run(script, **_kwargs):
            return subprocess.run(["bash", "-euo", "pipefail", "-c", script], env=env, check=False).returncode

        with patch.object(updater, "RELEASE_FILE", str(self.release_file)), \
             patch.object(updater, "download_file", side_effect=download), \
             patch.object(updater, "run_privileged_script", side_effect=run), \
             patch.object(updater.shutil, "which", return_value=None):
            with self.assertRaises(RuntimeError):
                updater.perform_update(self.manifest, self.local)
            self.assertIn('VERSION="1.0"', self.release_file.read_text())
            env["FAIL_INSTALL"] = "0"
            updater.perform_update(self.manifest, self.local)
        self.assertIn('VERSION="1.1"', self.release_file.read_text())


if __name__ == "__main__":
    unittest.main()
