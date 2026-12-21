import json
import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("node"), "Node.js is required for website JavaScript tests")
class WebsiteManifestTests(unittest.TestCase):
    def test_manifest_status_and_failure_paths(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        script = html.split('        const manifestStatus = ', 1)[1].split(
            '        const typedCmd = ', 1
        )[0]
        script = "const manifestStatus = " + script
        actual = json.loads((ROOT / "updates/manifest.json").read_text(encoding="utf-8"))
        cases = [
            (actual, "nie wskazuje nowszej"),
            ({"latest_version": "1.0.0", "releases": [{"version": "1.0.0"}]}, "nie wskazuje nowszej"),
            ({"latest_version": "1.1", "releases": [{"version": "1.1"}]}, "łatka OTA nie jest dostępna"),
            ({"latest_version": "1.1", "releases": [{"version": "1.1", "patch_deb_url": "https://example.org/a.deb", "patch_sha256": "a" * 64}]}, "wskazuje łatkę"),
            ({"latest_version": "1.1", "releases": []}, "Nie udało się"),
            (None, "Nie udało się"),
        ]
        node = r"""
const [script, cases] = JSON.parse(require("fs").readFileSync(0, "utf8"));
async function run(data) {
    const strong = {textContent: ""}, copy = {textContent: ""};
    const document = {getElementById: id => id === "manifest-status" ? {querySelector: () => strong} : copy};
    const fetch = () => data === null ? Promise.reject(new Error("offline")) :
        Promise.resolve({ok: true, json: () => Promise.resolve(data)});
    eval(script);
    await new Promise(resolve => setImmediate(resolve));
    return copy.textContent;
}
(async () => {
    for (const [data, expected] of cases) {
        const result = await run(data);
        if (!result.includes(expected)) throw new Error(`Expected ${expected}, got ${result}`);
    }
})().catch(err => { console.error(err); process.exitCode = 1; });
"""
        result = subprocess.run(
            ["node", "-e", node], input=json.dumps([script, cases]), text=True,
            capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
