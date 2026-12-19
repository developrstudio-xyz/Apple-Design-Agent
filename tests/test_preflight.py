import importlib.util
import json
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/apple-ui-design/scripts/preflight.py"
SPEC = importlib.util.spec_from_file_location("preflight", SCRIPT)
preflight = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(preflight)
scan = preflight.scan


class Check(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.archive = self.root / "Example.xcarchive"
        self.app = self.archive / "Products/Applications/Example.app"
        self.app.mkdir(parents=True)
        self.info = dict(CFBundleIdentifier="example.demo", CFBundleVersion="1",
                         CFBundleExecutable="Demo", CFBundleShortVersionString="1.0",
                         CFBundlePackageType="APPL", UIDeviceFamily=[1, 2])
        self.write_info()
        (self.app / "Demo").write_bytes(b"sample")

    def write_info(self):
        (self.app / "Info.plist").write_bytes(plistlib.dumps(self.info, fmt=plistlib.FMT_BINARY))

    def make_mac(self):
        contents = self.app / "Contents"
        (contents / "MacOS").mkdir(parents=True)
        (self.app / "Info.plist").rename(contents / "Info.plist")
        (self.app / "Demo").rename(contents / "MacOS/Demo")

    def test_archive(self):
        r = scan(self.archive, "ipad")
        self.assertEqual(r["coverage"]["apps"], 1)
        self.assertEqual(r["coverage"]["plists"], 1)
        self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")
        self.assertFalse(any(i["check"] == "devices" for i in r["findings"]))

    def test_missing_or_empty_binary(self):
        for contents in (None, b""):
            with self.subTest(contents=contents):
                if contents is None:
                    (self.app / "Demo").unlink()
                else:
                    (self.app / "Demo").write_bytes(contents)
                result = scan(self.app, "ios")
                self.assertEqual(result["result"], "BLOCKED")
                self.assertTrue(any(i["check"] == "executable" for i in result["findings"]))

    def test_package_type(self):
        self.info["CFBundlePackageType"] = "FMWK"
        self.write_info()
        self.assertEqual(scan(self.app, "ios")["result"], "BLOCKED")

    def test_device_family(self):
        for platform, family in (("ios", [2]), ("ipad", [1]), ("ios", [True]), ("ipad", "2")):
            with self.subTest(platform=platform, family=family):
                self.info["UIDeviceFamily"] = family
                self.write_info()
                r = scan(self.app, platform)
                self.assertTrue(any(i["check"] == "devices" for i in r["findings"]))
                self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")

    def test_invalid_manifests(self):
        collected = dict(NSPrivacyCollectedDataType="Data", NSPrivacyCollectedDataTypeLinked=True,
                         NSPrivacyCollectedDataTypeTracking=False, NSPrivacyCollectedDataTypePurposes=["Purpose"])
        known = dict(NSPrivacyAccessedAPIType="API", NSPrivacyAccessedAPITypeReasons=["Reason"])
        invalid = [
            dict(NSPrivacyTracking=1),
            dict(NSPrivacyTracking=True, NSPrivacyTrackingDomains=[]),
            dict(NSPrivacyTrackingDomains=["", 1]),
            dict(NSPrivacyAccessedAPITypes=["wrong"]),
            dict(NSPrivacyAccessedAPITypes=[dict(known, NSPrivacyAccessedAPIType=1)]),
            dict(NSPrivacyAccessedAPITypes=[dict(known, NSPrivacyAccessedAPITypeReasons=[])]),
            dict(NSPrivacyCollectedDataTypes=[dict(collected, NSPrivacyCollectedDataTypeLinked=1)]),
            dict(NSPrivacyCollectedDataTypes=[dict(collected, NSPrivacyCollectedDataTypeTracking="no")]),
            dict(NSPrivacyCollectedDataTypes=[dict(collected, NSPrivacyCollectedDataTypePurposes=[])]),
            dict(NSPrivacyCollectedDataTypes=[dict(collected, NSPrivacyCollectedDataTypePurposes=[" "])]),
        ]
        for data in invalid:
            with self.subTest(manifest=data):
                (self.app / "PrivacyInfo.xcprivacy").write_bytes(plistlib.dumps(data))
                self.assertEqual(scan(self.app, "ios")["result"], "BLOCKED")
                self.assertEqual(scan(self.root, "ios")["result"], "MANUAL REVIEW REQUIRED")

    def test_valid_manifest_structure(self):
        data = dict(NSPrivacyTracking=False, NSPrivacyTrackingDomains=[],
                    NSPrivacyCollectedDataTypes=[dict(
                        NSPrivacyCollectedDataType="NSPrivacyCollectedDataTypeEmailAddress",
                        NSPrivacyCollectedDataTypeLinked=True, NSPrivacyCollectedDataTypeTracking=False,
                        NSPrivacyCollectedDataTypePurposes=["NSPrivacyCollectedDataTypePurposeAppFunctionality"])],
                    NSPrivacyAccessedAPITypes=[dict(
                        NSPrivacyAccessedAPIType="NSPrivacyAccessedAPICategoryUserDefaults",
                        NSPrivacyAccessedAPITypeReasons=["CA92.1"])])
        (self.app / "PrivacyInfo.xcprivacy").write_bytes(plistlib.dumps(data))
        r = scan(self.app, "ios")
        self.assertEqual(r["coverage"]["manifests"], 1)
        self.assertFalse(any(i["check"] == "privacy" for i in r["findings"]))

    def test_source(self):
        (self.root / "Example.entitlements").write_bytes(plistlib.dumps({}))
        r = scan(self.root, "mac")
        self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")
        self.assertEqual(r["coverage"]["entitlements"], 1)
        self.assertEqual(r["coverage"]["signed_entitlements"], 0)
        self.assertTrue(any(i["check"] == "build" for i in r["findings"]))

    def test_damaged(self):
        (self.app / "Info.plist").write_bytes(b"broken")
        r = scan(self.app, "ios")
        self.assertEqual(r["result"], "BLOCKED")
        self.assertEqual([i["check"] for i in r["findings"] if i["path"] == "Info.plist"], ["plist"])

    @patch.object(preflight.sys, "platform", "darwin")
    @patch.object(preflight.subprocess, "run")
    def test_platform_mismatch(self, run):
        r = scan(self.app, "mac")
        self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")
        self.assertTrue(any(i["check"] == "target" for i in r["findings"]))
        self.assertFalse(any(i["check"] == "2.4.5" for i in r["findings"]))
        self.make_mac()
        self.assertTrue(any(i["check"] == "target" for i in scan(self.app, "ios")["findings"]))
        run.assert_not_called()

    @patch.object(preflight.sys, "platform", "darwin")
    @patch.object(preflight.subprocess, "run")
    def test_mac(self, run):
        self.make_mac()
        for enabled in (False, True):
            run.return_value.stdout = plistlib.dumps({"com.apple.security.app-sandbox": enabled})
            r = scan(self.app, "mac")
            self.assertEqual(r["result"] == "BLOCKED", not enabled)
            self.assertEqual(r["coverage"]["signed_entitlements"], 1)

    @patch.object(preflight.sys, "platform", "darwin")
    @patch.object(preflight.subprocess, "run")
    def test_unknown_entitlements(self, run):
        self.make_mac()
        for output in (b"", b"broken", plistlib.dumps([]), None):
            with self.subTest(output=output):
                if output is None:
                    run.side_effect = subprocess.TimeoutExpired("codesign", 20)
                else:
                    run.return_value.stdout = output
                r = scan(self.app, "mac")
                self.assertTrue(any(i["level"] == "unknown" and i["check"] == "signing" for i in r["findings"]))
                self.assertEqual(r["coverage"]["signed_entitlements"], 0)
                self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")

    def make_watch(self, app, **overrides):
        app.mkdir(parents=True, exist_ok=True)
        info = dict(self.info, UIDeviceFamily=[4], CFBundleSupportedPlatforms=["WatchOS"],
                    WKApplication=True, CFBundleIdentifier="example.demo.watch")
        info.update(overrides)
        (app / "Info.plist").write_bytes(plistlib.dumps(info))
        (app / "Demo").write_bytes(b"sample")
        return app

    def test_watch_standalone(self):
        self.make_watch(self.app)
        for target in (self.app, self.archive):
            r = scan(target, "watch")
            self.assertEqual(r["coverage"]["apps"], 1)
            self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")
            self.assertFalse(any(i["check"] in {"target", "watch", "companion", "devices"}
                                 for i in r["findings"]))
        run = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.app), "--platform", "watch"],
                             capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(run.stdout)["coverage"]["apps"], 1)

    def test_watch_companion(self):
        watch = self.make_watch(self.app / "Watch/Timer.app", WKCompanionAppBundleIdentifier="example.demo")
        (self.app / "PrivacyInfo.xcprivacy").write_bytes(b"unrelated invalid host manifest")
        (self.app / "Demo").unlink()
        for target in (self.app, self.archive):
            r = scan(target, "watch")
            self.assertEqual(r["coverage"]["apps"], 1)
            self.assertEqual(r["coverage"]["plists"], 1)
            self.assertEqual(r["coverage"]["manifests"], 0)
            self.assertFalse(any(i["check"] == "companion" for i in r["findings"]))
            self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")
        self.make_watch(watch, WKCompanionAppBundleIdentifier="example.unrelated")
        r = scan(self.archive, "watch")
        self.assertTrue(any(i["check"] == "companion" and i["level"] == "review" for i in r["findings"]))
        (watch / "PrivacyInfo.xcprivacy").write_bytes(b"invalid watch manifest")
        self.assertEqual(scan(self.archive, "watch")["result"], "BLOCKED")

    def test_watch_wrapper(self):
        self.make_watch(self.app / "Nested.app", WKApplication=False, WKWatchKitApp=True)
        (self.app / "Info.plist").write_bytes(plistlib.dumps({"WKWatchOnly": True}))
        r = scan(self.archive, "watch")
        self.assertEqual(r["coverage"]["apps"], 1)
        self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")
        self.assertFalse(any(i["check"] in {"target", "watch", "companion"} for i in r["findings"]))

    def test_watch_missing_or_ambiguous(self):
        (self.app / "PrivacyInfo.xcprivacy").write_bytes(b"invalid host manifest")
        for count in (0, 2):
            for i in range(count):
                self.make_watch(self.app / f"Watch/Timer{i}.app")
            r = scan(self.archive, "watch")
            self.assertEqual(r["coverage"]["apps"], 0)
            self.assertEqual(r["coverage"]["manifests"], 0)
            self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")
            self.assertTrue(any(i["check"] == "target" and i["level"] == "unknown" for i in r["findings"]))

    def test_watch_incomplete_evidence(self):
        self.make_watch(self.app, CFBundleSupportedPlatforms=["WatchSimulator"], UIDeviceFamily=[1],
                        WKApplication=False, WKCompanionAppBundleIdentifier="example.demo")
        r = scan(self.app, "watch")
        checks = {i["check"] for i in r["findings"]}
        self.assertTrue({"devices", "target", "watch", "companion"}.issubset(checks))
        self.assertEqual(r["result"], "MANUAL REVIEW REQUIRED")

    def test_cli(self):
        for path, code in ((self.app, 0), (self.root / "missing", 2), (self.archive, 1)):
            with self.subTest(path=path):
                if code == 1:
                    (self.app / "Demo").unlink()
                r = subprocess.run([sys.executable, "-B", str(SCRIPT), str(path), "--platform", "ios"],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, code)
                if code != 2:
                    self.assertEqual(json.loads(r.stdout)["result"] == "BLOCKED", code == 1)
