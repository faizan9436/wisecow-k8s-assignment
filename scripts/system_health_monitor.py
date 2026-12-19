#!/usr/bin/env python3
"""
System Health Monitoring Script (AccuKnox QA Trainee Assignment - Problem Statement 2, Objective 1)

Monitors CPU usage, memory usage, disk space, and top running processes on a
Linux system. If any metric exceeds its threshold, an alert is printed to the
console and appended to a log file.

Usage:
    python3 system_health_monitor.py [--cpu 80] [--memory 80] [--disk 85]
                                     [--log health_alerts.log] [--interval 0]

With --interval 0 (default) the script runs once and exits. With a positive
interval it keeps checking every N seconds until interrupted (Ctrl+C).
Only the Python standard library is used, so no installation is needed.
"""

import argparse
import os
import shutil
import sys
import time
from datetime import datetime


def cpu_usage_percent(sample_seconds=0.5):
    """Return overall CPU usage % by sampling /proc/stat twice."""
    def read_cpu_times():
        with open("/proc/stat", "r") as fh:
            parts = fh.readline().split()
        values = list(map(int, parts[1:]))
        idle = values[3] + values[4]  # idle + iowait
        total = sum(values)
        return idle, total

    idle1, total1 = read_cpu_times()
    time.sleep(sample_seconds)
    idle2, total2 = read_cpu_times()
    idle_delta = idle2 - idle1
    total_delta = total2 - total1
    if total_delta == 0:
        return 0.0
    return round(100.0 * (1 - idle_delta / total_delta), 2)


def memory_usage_percent():
    """Return memory usage % from /proc/meminfo (MemTotal vs MemAvailable)."""
    info = {}
    with open("/proc/meminfo", "r") as fh:
        for line in fh:
            key, _, rest = line.partition(":")
            info[key.strip()] = int(rest.split()[0])  # value in kB
    total = info["MemTotal"]
    available = info.get("MemAvailable", info.get("MemFree", 0))
    return round(100.0 * (1 - available / total), 2)


def disk_usage_percent(path="/"):
    """Return disk usage % for the given path."""
    usage = shutil.disk_usage(path)
    return round(100.0 * usage.used / usage.total, 2)


def top_processes(limit=5):
    """Return the top processes by CPU time from /proc (pid, name, cpu_ticks)."""
    processes = []
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            with open(f"/proc/{pid}/stat", "r") as fh:
                fields = fh.read().rsplit(")", 1)
            name = fields[0].split("(", 1)[1]
            rest = fields[1].split()
            utime, stime = int(rest[11]), int(rest[12])
            processes.append((utime + stime, int(pid), name))
        except (FileNotFoundError, PermissionError, IndexError, ValueError):
            continue
    processes.sort(reverse=True)
    return processes[:limit]


def check_health(cpu_threshold, memory_threshold, disk_threshold, log_path):
    """Run one health check; print a report and log any threshold breaches."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cpu = cpu_usage_percent()
    memory = memory_usage_percent()
    disk = disk_usage_percent("/")
    processes = top_processes()

    print(f"\n[{timestamp}] System Health Report")
    print(f"  CPU usage    : {cpu}%  (threshold {cpu_threshold}%)")
    print(f"  Memory usage : {memory}%  (threshold {memory_threshold}%)")
    print(f"  Disk usage   : {disk}%  (threshold {disk_threshold}%)")
    print("  Top processes by CPU time:")
    for ticks, pid, name in processes:
        print(f"    PID {pid:<7} {name:<25} cpu_ticks={ticks}")

    alerts = []
    if cpu > cpu_threshold:
        alerts.append(f"ALERT: CPU usage {cpu}% exceeds threshold {cpu_threshold}%")
    if memory > memory_threshold:
        alerts.append(f"ALERT: Memory usage {memory}% exceeds threshold {memory_threshold}%")
    if disk > disk_threshold:
        alerts.append(f"ALERT: Disk usage {disk}% exceeds threshold {disk_threshold}%")

    if alerts:
        for alert in alerts:
            print(f"  {alert}")
        with open(log_path, "a") as log:
            for alert in alerts:
                log.write(f"[{timestamp}] {alert}\n")
        print(f"  Alerts written to {log_path}")
    else:
        print("  Status: OK - all metrics within thresholds.")
    return alerts


def main():
    parser = argparse.ArgumentParser(description="Linux system health monitor")
    parser.add_argument("--cpu", type=float, default=80.0, help="CPU alert threshold %% (default 80)")
    parser.add_argument("--memory", type=float, default=80.0, help="Memory alert threshold %% (default 80)")
    parser.add_argument("--disk", type=float, default=85.0, help="Disk alert threshold %% (default 85)")
    parser.add_argument("--log", default="health_alerts.log", help="Alert log file path")
    parser.add_argument("--interval", type=int, default=0,
                        help="Repeat every N seconds (0 = run once)")
    args = parser.parse_args()

    if not os.path.exists("/proc/stat"):
        print("This script requires Linux (/proc not found).", file=sys.stderr)
        sys.exit(1)

    try:
        while True:
            check_health(args.cpu, args.memory, args.disk, args.log)
            if args.interval <= 0:
                break
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nMonitoring stopped by user.")


if __name__ == "__main__":
    main()
