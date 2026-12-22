import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import re
import tarfile
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("image_digests", ROOT / "scripts/image-digests.py")
image_digests = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(image_digests)
MANIFEST = "application/vnd.oci.image.manifest.v1+json"
INDEX = "application/vnd.oci.image.index.v1+json"
CONFIG = "application/vnd.oci.image.config.v1+json"
PLATFORM = {"os": "linux", "architecture": "amd64"}


class TestOCIArchive(unittest.TestCase):
    def setUp(self):
        self.files = {}

    def blob(self, media, data, **fields):
        if not isinstance(data, bytes):
            data = json.dumps(data).encode()
        digest = hashlib.sha256(data).hexdigest()
        self.files[f"blobs/sha256/{digest}"] = data
        return {"mediaType": media, "digest": f"sha256:{digest}", "size": len(data), **fields}

    def manifest(self, platform=PLATFORM, **fields):
        self.layer = self.blob("application/vnd.oci.image.layer.v1.tar", b"sample layer")
        return self.blob(MANIFEST, {"schemaVersion": 2, "mediaType": MANIFEST,
                                    "config": self.blob(CONFIG, platform),
                                    "layers": [self.layer]}, **fields)

    def run_archive(self, descriptors=None):
        if descriptors is not None:
            self.files["index.json"] = json.dumps({"schemaVersion": 2,
                                                   "manifests": descriptors}).encode()
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "image.tar"
            with tarfile.open(archive, "w") as handle:
                for name, body in self.files.items():
                    member = tarfile.TarInfo(name)
                    member.size = len(body)
                    handle.addfile(member, io.BytesIO(body))
            stdout, stderr = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                status = image_digests.main(archive)
            return status, stdout.getvalue(), stderr.getvalue()

    def test_nested_platform_manifest_with_annotations_and_attestation(self):
        image = self.manifest(platform=PLATFORM) | {
            "platform": PLATFORM, "annotations": {"org.opencontainers.image.title": "Worker"}}
        attestation = self.blob(
            MANIFEST, {"schemaVersion": 2, "mediaType": MANIFEST,
                       "config": self.blob(CONFIG, {"os": "unknown", "architecture": "unknown"}),
                       "layers": [self.blob("application/vnd.in-toto+json", b"{}")]},
            annotations={"vnd.docker.reference.type": "attestation-manifest",
                         "vnd.docker.reference.digest": image["digest"]})
        nested = self.blob(INDEX, {"schemaVersion": 2, "mediaType": INDEX,
                                   "manifests": [attestation, image]})
        status, output, _ = self.run_archive([nested])
        self.assertEqual(status, 0)
        self.assertIn(f"<image-name>@{image['digest']}", output)

    def test_top_level_manifest_uses_config_platform(self):
        image = self.manifest()
        self.assertEqual(self.run_archive([image])[0], 0)

    def test_absent_or_ambiguous_platform_is_refused(self):
        foreign = self.manifest({"os": "linux", "architecture": "arm64"})
        self.assertIn("no linux/amd64", self.run_archive([foreign])[2])
        native = self.manifest()
        status, output, error = self.run_archive([native, native])
        self.assertEqual(status, 1)
        self.assertEqual(output, "")
        self.assertIn("multiple linux/amd64", error)

    def test_tampered_manifest_layer_and_platform_are_refused(self):
        native = self.manifest()
        for entry in (native, self.layer):
            with self.subTest(digest=entry["digest"]):
                path = "blobs/sha256/" + entry["digest"][7:]
                original = self.files[path]
                self.files[path] = bytes([original[0] ^ 1]) + original[1:]
                self.assertEqual(self.run_archive([native])[0], 1)
                self.files[path] = original
        foreign = self.manifest({"os": "linux", "architecture": "arm64"})
        self.assertEqual(self.run_archive([foreign | {"platform": PLATFORM}])[0], 1)

    def test_docker_archive_warning_is_preserved(self):
        self.files["manifest.json"] = json.dumps([{"Config": "example.json"}]).encode()
        status, output, error = self.run_archive()
        self.assertEqual(status, 2)
        self.assertIn("NOT AVAILABLE", output)
        self.assertIn("--output type=oci", error)


class TestWorkerBuildInputs(unittest.TestCase):
    def test_worker_context_and_copy_share_exact_allowlist(self):
        docker_dir = ROOT / "backend/worker-image"
        ignore = (docker_dir / "Dockerfile.dockerignore").read_text().splitlines()
        self.assertIn("**", ignore)
        allowed = {line[1:] for line in ignore if line.startswith("!")}
        dockerfile = (docker_dir / "Dockerfile").read_text().replace("\\\n", " ")
        copied = {source for line in dockerfile.splitlines() if line.startswith("COPY ")
                  for source in line.split()[1:-1]}
        self.assertEqual(copied, allowed)
        self.assertTrue(all(not re.search(r"[*?\[\]]", path) and (ROOT / path).is_file()
                            for path in copied))
        for directory in ("backend/contracts", "backend/worker"):
            self.assertNotIn(directory + "/unlisted-marker.txt", allowed)


if __name__ == "__main__":
    unittest.main()
