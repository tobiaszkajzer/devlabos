# Changelog

## Unreleased

- Validate the OTA manifest and report network or missing-patch errors instead of
  mistaking a source-only GitHub release for an installable OTA update.
- Validate the same manifest fields on the website and compare numeric versions
  against the published 1.0 ISO.

## v1.1

- Hardened OTA updates: a newer version requires a patch and a valid SHA256,
  with verification before installation and version changes only after success.
- Downloaded patches use a private temporary directory and are installed through
  APT with dependencies; failures in the optional dinstall update are reported.
- Fixed equivalent version comparisons and GUI error reporting. Added focused
  updater tests and pinned the existing ISO link to its actual v1.0.0 release.
- This is a source and system-overlay release. No v1.1 ISO or OTA patch is
  published; the OTA manifest continues to advertise the available 1.0 release.
