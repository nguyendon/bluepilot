# Personal BluePilot installer

Alternative installer for the inactive Christmas preview toggle on BluePilot 7.1.
It uses comma's installer, configured to clone `nguyendon/bluepilot` directly on
`bp-christmas-preview`. It avoids the sunnypilot installer endpoint and repository
redirect used by the previous installation URL.

The application branch was verified at
`cac93979f54823af8938eec0efcdccc34670a163`; the installer follows the branch, not a
hardcoded commit. No driving behavior or driver monitoring changes are included.

## Reproduce

```sh
mkdir -p dist
python3 -m unittest -v
python3 build_installer.py dist/install
```

The build refuses a base that does not match the reviewed SHA-256. It edits only
the two reserved, null-terminated repository and branch strings, preserving the
binary's length and every other byte. This is the string replacement mechanism
provided by the upstream installer. It does not modify executable instructions.

The downloader sends `AGNOSSetup-19.9` and device type `tizi`, matching the comma
3X on BluePilot 7.1's AGNOS. The bare `AGNOSSetup` user-agent returns a different,
legacy binary. Installer version 1 used that legacy request and is superseded.
The corrected package is version 2. Stock BP was subsequently reported to reboot
too, so the request mismatch is not established as the cause of the device issue.

References:
- https://github.com/commaai/openpilot/blob/master/openpilot/selfdrive/ui/installer/installer.cc
- https://github.com/sshane/openpilot-installer-generator
- https://docs.comma.ai/how-to/turn-the-speed-blue/

## Validation limits

This package is for the Ford's comma 3X, not the Rivian/AdventurePilot installation.
Local packaging and download checks do not verify device boot or UI rendering.
The previous 0% failure has not been reproduced on a physical device; this is an
alternative installation path, not a confirmed diagnosis of that failure.

The upstream binary is distributed under comma's MIT license (LICENSE).
Assisted-by: Codex
