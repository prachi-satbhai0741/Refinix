#!/usr/bin/env python3
"""Report the identities of a saved image archive.

They are different objects and a deployment reference needs the right one:

  manifest digest  the value in `name@sha256:...` — what a deployment pins
  config digest    identifies the image *configuration object* only
  archive checksum integrity of the transferred .tar file itself

Read the manifest descriptor from an explicit OCI export instead of inferring
its identity from `docker image inspect .Id` or the selected build engine.

**Two archive formats exist, and only one carries a manifest digest.**

  OCI layout (`index.json`)      — `buildx build --output type=oci,...`.
  Docker Archive (`manifest.json`) — may be produced by `docker save`, including
                                     after a BuildKit build. No manifest digest
                                     is recorded by this format.
                                     This script says so rather than inventing
                                     a value or presenting the config digest as
                                     if it were one.

    python3 scripts/image-digests.py worker.tar

Standard library only. Reads the archive; changes nothing.
"""

import hashlib
import json
import re
import sys
import tarfile


def _archive_sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


INDEX_TYPES = {
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
}
MANIFEST_TYPES = {
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
}
CONFIG_TYPES = {
    "application/vnd.oci.image.config.v1+json",
    "application/vnd.docker.container.image.v1+json",
}
MAX_METADATA_BYTES = 8 * 1024 * 1024


def _member(tar: tarfile.TarFile, name: str):
    matches = [member for member in tar.getmembers() if member.name == name]
    if len(matches) != 1 or not matches[0].isfile():
        raise ValueError("archive member is missing, ambiguous or irregular")
    return tar.extractfile(matches[0])


def _metadata(handle):
    raw = handle.read(MAX_METADATA_BYTES + 1)
    if len(raw) > MAX_METADATA_BYTES:
        raise ValueError("image metadata exceeds the size limit")
    return json.loads(raw)


def _descriptor_blob(tar, descriptor, *, metadata=False):
    digest = descriptor["digest"]
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError("image descriptor has an invalid digest")
    expected = descriptor["size"]
    if type(expected) is not int or expected < 0:
        raise ValueError("image descriptor has an invalid size")
    if metadata and expected > MAX_METADATA_BYTES:
        raise ValueError("image metadata exceeds the size limit")
    calculated = hashlib.sha256()
    chunks = []
    with _member(tar, f"blobs/sha256/{digest[7:]}") as handle:
        remaining = expected
        for block in iter(lambda: handle.read(1 << 20), b""):
            remaining -= len(block)
            if remaining < 0:
                raise ValueError("image descriptor size mismatch")
            calculated.update(block)
            if metadata:
                chunks.append(block)
    if remaining or calculated.hexdigest() != digest[7:]:
        raise ValueError("image descriptor digest or size mismatch")
    if metadata:
        return json.loads(b"".join(chunks))


def _platform_matches(platform):
    return platform.get("os") == "linux" and platform.get("architecture") == "amd64"


def _image_candidates(tar, descriptors, *, depth=0):
    if depth > 8:
        raise ValueError("image index nesting exceeds the depth limit")
    for entry in descriptors:
        media_type = entry["mediaType"]
        platform = entry.get("platform")
        if media_type in INDEX_TYPES:
            if platform is not None and not _platform_matches(platform):
                continue
            document = _descriptor_blob(tar, entry, metadata=True)
            if document.get("mediaType", media_type) != media_type or document.get("schemaVersion") != 2:
                raise ValueError("image index does not match its descriptor")
            yield from _image_candidates(tar, document["manifests"], depth=depth + 1)
        elif media_type in MANIFEST_TYPES:
            if platform is not None and not _platform_matches(platform):
                continue
            document = _descriptor_blob(tar, entry, metadata=True)
            if document.get("mediaType", media_type) != media_type or document.get("schemaVersion") != 2:
                raise ValueError("image manifest does not match its descriptor")
            config_ref = document["config"]
            annotations = entry.get("annotations", {})
            attestation = annotations.get("vnd.docker.reference.type") == "attestation-manifest"
            if attestation or document.get("artifactType"):
                # BuildKit attestations carry a subject reference and in-toto
                # payloads. Ordinary OCI annotations do not change image type.
                subject = (document.get("subject", {}).get("digest")
                           or annotations.get("vnd.docker.reference.digest", ""))
                layers = document["layers"]
                if (subject and re.fullmatch(r"sha256:[0-9a-f]{64}", subject)
                        and layers and all(layer["mediaType"] == "application/vnd.in-toto+json"
                                           for layer in layers)):
                    continue
                raise ValueError("unrecognised image artifact")
            if config_ref["mediaType"] not in CONFIG_TYPES:
                raise ValueError("image manifest has an unsupported config type")
            config = _descriptor_blob(tar, config_ref, metadata=True)
            if not _platform_matches(config):
                if platform is not None:
                    raise ValueError("image config platform contradicts its descriptor")
                continue
            yield entry, document


def _oci(tar: tarfile.TarFile, archive: str) -> int:
    with _member(tar, "index.json") as handle:
        index = _metadata(handle)
    if index.get("schemaVersion") != 2:
        raise ValueError("unsupported image index schema")
    candidates = []
    for candidate in _image_candidates(tar, index["manifests"]):
        if candidates:
            raise ValueError("multiple linux/amd64 image manifests in this archive")
        candidates.append(candidate)
    if not candidates:
        raise ValueError("no linux/amd64 image manifest in this archive")
    entry, document = candidates[0]
    manifest_digest = entry["digest"]
    for layer in document["layers"]:
        _descriptor_blob(tar, layer)

    print(f"format           OCI layout (index.json)")
    print(f"manifest_digest  {manifest_digest}")
    print(f"config_digest    {document['config']['digest']}")
    print(f"archive_sha256   sha256:{archive}")
    print(f"layers           {len(document['layers'])}")
    print(f"deployment_ref   <image-name>@{manifest_digest}")
    return 0


def _docker_archive(tar: tarfile.TarFile, archive: str) -> int:
    with _member(tar, "manifest.json") as handle:
        entries = _metadata(handle)
    entry = entries[0] if len(entries) == 1 else {}
    config_name = entry.get("Config", "")
    config_digest = ("sha256:" + config_name.split("/")[-1].removesuffix(".json")
                     if config_name else "unavailable")
    print("format           Docker Archive (manifest.json)")
    print("manifest_digest  NOT AVAILABLE — this format records no manifest digest")
    print(f"config_digest    {config_digest}")
    print(f"archive_sha256   sha256:{archive}")
    print(f"layers           {len(entry.get('Layers') or [])}")
    print(f"repo_tags        {entry.get('RepoTags')}")
    print("", file=sys.stderr)
    print("A deployment reference needs a manifest digest, which this archive "
          "does not contain. Export explicitly with "
          "`docker buildx build --builder <docker-container-builder> "
          "--output type=oci,dest=worker.oci.tar ...`. See the pinned builder "
          "setup in docs/worker-operations.md. Enabling BuildKit alone "
          "does not select the archive format; do not change Docker's image "
          "store or push to a registry to work around this error.", file=sys.stderr)
    return 2


def main(path: str) -> int:
    try:
        archive = _archive_sha256(path)
        with tarfile.open(path) as tar:
            names = set(tar.getnames())
            if "index.json" in names:
                return _oci(tar, archive)
            if "manifest.json" in names:
                return _docker_archive(tar, archive)
    except (OSError, tarfile.TarError, KeyError, ValueError, TypeError, AttributeError) as exc:
        print(f"invalid image archive: {exc}", file=sys.stderr)
        return 1
    print("unrecognised archive: neither index.json nor manifest.json is present",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
