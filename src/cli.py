"""Main CLI entry point for the Controlled File Security Simulator.

Run:  python -m src.cli <command>

Commands:
  setup       Generate synthetic data + manifest (Section 1)
  discover    Read-only system/file report (Section 2)
  demo        Run the encryption demonstration (Section 3 + 6)
  events      Append mock security events (Section 5)
  recover     Run the recovery utility (Section 7)
  dashboard   Generate the offline HTML demo dashboard
  all         setup -> demo -> events -> recover -> dashboard
"""

from __future__ import annotations

import argparse
import json

from rich.console import Console
from rich.table import Table

from src.common.config import LabConfig
from src.common.paths import SandboxGuard
from src import setup_env, discovery, demo_engine, events_sim, dashboard
from recovery import recover as recovery_mod

console = Console()


def _guard(config: LabConfig) -> SandboxGuard:
    return SandboxGuard(config.workspace)


def cmd_setup(config, guard):
    manifest = setup_env.generate(config, guard)
    console.print(f"[green]Generated {len(manifest['files'])} synthetic files[/green] "
                  f"in {guard.synthetic}")
    console.print(f"Manifest: {guard.manifest_path}")


def cmd_discover(config, guard):
    report = discovery.full_report(guard)
    sysinfo = report["system"]
    table = Table(title="System Discovery (read-only)")
    table.add_column("Field"); table.add_column("Value")
    for k, v in sysinfo.items():
        table.add_row(k, str(v))
    table.add_row("drives", ", ".join(report["drives"]))
    table.add_row("user_profiles", ", ".join(report["user_profiles"]) or "-")
    console.print(table)
    console.print("[bold]Access assessment:[/bold]", report["access"])
    console.print("[bold]Synthetic data:[/bold]", report["synthetic"])


def cmd_demo(config, guard):
    result = demo_engine.run_demo(config, guard)
    console.print(f"[green]Demo complete[/green]: {result['processed']} encrypted, "
                  f"{result['skipped']} skipped using {result['algorithm']}")
    console.print(f"Key identifier: {result['key_identifier']}")

    # Show the on-screen encryption notice (academic ransom-note demo).
    if result.get("notice_text"):
        from rich.panel import Panel
        console.print(Panel.fit(
            result["notice_text"].strip(),
            title="[bold yellow]ENCRYPTION NOTICE (SIMULATION)[/bold yellow]",
            border_style="red",
        ))
        console.print(f"Notice file dropped: {result['notice_file']}")
        console.print(f"On-screen notice (open in browser): {result['notice_html']}")
    console.print(f"[italic]{result['completion_message']}[/italic]")


def cmd_events(config, guard):
    events = events_sim.simulate(config, guard)
    console.print(f"[green]Logged {len(events)} mock security events[/green] "
                  f"(all simulated) to {guard.logs / 'mock_events.jsonl'}")


def cmd_recover(config, guard):
    report = recovery_mod.recover(config, guard)
    s = report["summary"]
    console.print(f"[green]Recovery complete[/green]: {s['recovered']} recovered, "
                  f"{s['verified']} verified, {s['failed']} failed")
    console.print(f"Report: {guard.recovered / 'recovery_report.json'}")


def cmd_dashboard(config, guard):
    out = dashboard.build(config, guard)
    console.print(f"[green]Dashboard generated[/green]: {out}")
    console.print("Open this file in a browser (works offline).")


def cmd_all(config, guard):
    cmd_setup(config, guard)
    cmd_demo(config, guard)
    cmd_events(config, guard)
    cmd_recover(config, guard)
    cmd_dashboard(config, guard)
    console.print("\n[bold cyan]Full demonstration finished — "
                  "open the dashboard.html shown above.[/bold cyan]")


COMMANDS = {
    "setup": cmd_setup,
    "discover": cmd_discover,
    "demo": cmd_demo,
    "events": cmd_events,
    "recover": cmd_recover,
    "dashboard": cmd_dashboard,
    "all": cmd_all,
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Controlled File Security Simulator (academic)")
    parser.add_argument("command", choices=COMMANDS.keys())
    parser.add_argument("--config", default=None, help="Path to lab_config.yaml")
    args = parser.parse_args()

    config = LabConfig.load(args.config)
    guard = _guard(config)
    COMMANDS[args.command](config, guard)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
