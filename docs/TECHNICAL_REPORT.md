# Technical Report — Controlled File Security, Access Control & Recovery Simulator

## 1. Abstract

This project is an academic demonstration of file-security concepts:
read-only system/access assessment, authenticated cryptographic
transformation of sample data, mock security-event monitoring, and
verified data recovery. It operates **exclusively on synthetic,
application-generated files within a sandboxed workspace** and is intended
to be run inside an isolated virtual machine.

## 2. Objectives

- Demonstrate how user privileges and file permissions affect access,
  without bypassing the operating system.
- Demonstrate standard encryption/decryption (AES-256-GCM, Fernet) on
  sample data while preserving originals.
- Produce structured activity logs suitable for log-analysis exercises.
- Demonstrate a complete, verifiable recovery workflow.

## 3. Technology Stack

| Concern | Choice |
|---|---|
| Language | Python 3.11+ |
| Cryptography | `cryptography` (AES-256-GCM / Fernet) |
| Integrity | `hashlib` SHA-256 |
| Config | PyYAML |
| Logging | JSON Lines |
| CLI/Output | argparse + rich |
| Tests | pytest |
| Packaging | PyInstaller |

## 4. Architecture

The system is a set of modules coordinated by a CLI, all sharing common
services (config, path guard, crypto, logging).

```
                   ┌─────────────┐
                   │   cli.py    │
                   └──────┬──────┘
        ┌───────────┬─────┼───────────┬────────────┐
        ▼           ▼     ▼           ▼            ▼
   setup_env   discovery  demo_engine events_sim  (recovery/recover.py)
        │           │          │          │            │
        └───────────┴────┬─────┴──────────┴────────────┘
                         ▼
          common/: paths (SandboxGuard), config,
                   crypto, logutil
                         ▼
                  lab_workspace/  (sandbox)
```

### 4.1 Safety controls (design-level)

1. **SandboxGuard** (`src/common/paths.py`) resolves every path and raises
   `SandboxViolation` if it escapes `lab_workspace/`. This structurally
   prevents drive walking, path traversal, and arbitrary-directory access.
2. Encryption outputs are **separate `.enc` copies**; originals are never
   modified or deleted (verified by `test_roundtrip.py`).
3. Security events are **mock journal entries only** — no real recovery
   mechanism, backup, registry, or security software is touched.
4. Activity logs store a **key identifier (hash)**, never raw key material
   (verified by `test_keys_not_in_activity_log`).
5. The recovery utility provides **full reversibility** with SHA-256
   verification against the manifest.

## 5. Module Reference

| Module | Spec section | Responsibility |
|---|---|---|
| `setup_env.py` | §1 | Generate synthetic files; write manifest with SHA-256 |
| `discovery.py` | §2 | Read-only host/OS/user/drive/permission/file stats |
| `demo_engine.py` | §3, §6 | Encrypt samples to `.enc`; structured logging |
| `config.py` | §4 | Load/validate configurable parameters |
| `events_sim.py` | §5 | Append mock security events |
| `logutil.py` | §6 | 11-field JSONL activity records |
| `recover.py` | §7 | Decrypt, reconstruct, SHA-256 verify, report |

## 6. Data Formats

### 6.1 Encrypted container (`demo_output/<name>.enc`)
`MAGIC("LABENC01") | uint32 header_len | header(JSON) | ciphertext`
The header carries algorithm, nonce (AES-GCM) and original filename, so
recovery is self-contained given the session key.

### 6.2 Activity log record (JSONL)
Fields: timestamp, hostname, username, experiment_id, sample_filename,
original_extension, output_extension, algorithm, key_identifier,
processing_status, integrity_status.

## 7. Cryptography

- **AES-256-GCM** — authenticated encryption; 96-bit random nonce per file;
  tampering is detected on decryption.
- **Fernet** — AES-128-CBC + HMAC-SHA256 (library recipe).
One key is generated per experiment run and stored in a sidecar
(`session_key.json`) for the authorised recovery tool.

## 8. Testing

`pytest` suite covers:
- Sandbox guard accepts valid paths and blocks traversal/absolute escapes.
- Full setup → demo → recover round-trip; originals unchanged; recovered
  bytes match originals by SHA-256 (both algorithms).
- Manifest checksum correctness.
- Raw keys absent from activity logs.

Result: **8 passed**.

## 9. Limitations & Ethics

This is a controlled demonstration, not security software. It deliberately
restricts itself to synthetic data in a sandbox, performs no privilege
escalation, no network activity, and no modification of real system state.
It should only be run in an isolated VM for educational purposes.

## 10. Reproduction

```
python -m pip install -r requirements.txt
python -m src.cli all
python -m recovery.recover
python -m pytest
```
