#!/usr/bin/env python3
"""
Log File Analyzer (AccuKnox QA Trainee Assignment - Problem Statement 2, Objective 3)

Analyzes a web server access log (Apache/Nginx combined log format) and
prints a summarized report:
  - total requests and unique visitors
  - status code breakdown, including the number of 404 errors
  - most requested pages
  - IP addresses with the most requests
  - requests per hour

Usage:
    python3 log_file_analyzer.py access.log [--top 5]

Only the Python standard library is used.
"""

import argparse
import re
import sys
from collections import Counter

# Apache/Nginx combined log format:
# 127.0.0.1 - - [19/Dec/2026:10:15:32 +0530] "GET /index.html HTTP/1.1" 200 2326 "-" "Mozilla/5.0"
LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) [^"]*" (?P<status>\d{3}) (?P<size>\S+)'
)


def parse_log(path):
    """Parse the log file and return counters plus a skipped-line count."""
    status_counter = Counter()
    page_counter = Counter()
    ip_counter = Counter()
    hour_counter = Counter()
    total = 0
    skipped = 0

    with open(path, "r", errors="ignore") as fh:
        for line in fh:
            match = LOG_PATTERN.match(line.strip())
            if not match:
                skipped += 1
                continue
            total += 1
            status_counter[match.group("status")] += 1
            page_counter[match.group("path")] += 1
            ip_counter[match.group("ip")] += 1
            # time looks like 19/Dec/2026:10:15:32 +0530 -> hour bucket 10
            hour_counter[match.group("time").split(":")[1]] += 1

    return total, skipped, status_counter, page_counter, ip_counter, hour_counter


def print_report(path, total, skipped, status_counter, page_counter, ip_counter, hour_counter, top):
    print(f"\nLog Analysis Report: {path}")
    print("-" * 50)
    print(f"Total requests parsed : {total}")
    print(f"Lines skipped         : {skipped}")
    print(f"Unique visitor IPs    : {len(ip_counter)}")

    print("\nStatus code breakdown:")
    for status, count in sorted(status_counter.items()):
        print(f"  {status}: {count}")
    print(f"  -> 404 errors: {status_counter.get('404', 0)}")

    print(f"\nTop {top} most requested pages:")
    for page, count in page_counter.most_common(top):
        print(f"  {count:>5}  {page}")

    print(f"\nTop {top} IP addresses by requests:")
    for ip, count in ip_counter.most_common(top):
        print(f"  {count:>5}  {ip}")

    print("\nRequests per hour:")
    for hour in sorted(hour_counter):
        print(f"  {hour}:00 - {hour_counter[hour]}")


def main():
    parser = argparse.ArgumentParser(description="Apache/Nginx access log analyzer")
    parser.add_argument("logfile", help="Path to the access log file")
    parser.add_argument("--top", type=int, default=5, help="How many top entries to show (default 5)")
    args = parser.parse_args()

    try:
        results = parse_log(args.logfile)
    except FileNotFoundError:
        print(f"Error: log file not found: {args.logfile}", file=sys.stderr)
        sys.exit(1)

    print_report(args.logfile, *results, top=args.top)


if __name__ == "__main__":
    main()
