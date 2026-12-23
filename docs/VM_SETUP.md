# Isolated VM Setup Guide (Section 1)

Run this project inside a disposable virtual machine so the demonstration
stays fully isolated. This covers VMware Workstation Player and VirtualBox.

## 1. Create the VM

1. Download an ISO for a test OS (e.g. Windows 10/11 Evaluation, or Ubuntu
   Desktop LTS).
2. Create a new VM:
   - **RAM:** 4 GB+   **Disk:** 40 GB   **CPUs:** 2
3. Install the OS normally inside the VM.

## 2. Isolate the network (important)

The simulator does **no** networking, but isolate the VM anyway as good lab
practice:

- **VirtualBox:** VM → Settings → Network → set Adapter 1 to
  *Host-only Adapter* or disable it entirely.
- **VMware:** VM → Settings → Network Adapter → *Host-only*, or uncheck
  *Connect at power on*.

Do **not** use shared folders or drag-and-drop with the host during the
experiment.

## 3. Install Python inside the VM

- Windows: install Python 3.11+ from python.org (check "Add to PATH").
- Linux: `sudo apt install python3 python3-pip`

Then, inside the project folder:

```
python -m pip install -r requirements.txt
```

## 4. Take a snapshot BEFORE running

Create a recovery point so you can roll back to a clean state.

- **VirtualBox:** Machine → *Take Snapshot…* → name it `pre-experiment`.
- **VMware:** VM → Snapshot → *Take Snapshot…* → name it `pre-experiment`.

## 5. Run the demonstration

```
python -m src.cli all
python -m recovery.recover
python -m pytest
```

All generated files live under `lab_workspace/` and can be deleted freely.

## 6. Reset when finished

Restore the `pre-experiment` snapshot to return the VM to its clean state,
or simply delete the `lab_workspace/` directory.
