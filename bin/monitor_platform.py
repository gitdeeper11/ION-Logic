#!/usr/bin/env python
"""Real-time platform monitoring launcher."""

import argparse
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.core.lfi import LFIComputer
from ion_logic.monitoring.coherence_tracker import CoherenceTracker
from ion_logic.monitoring.alert_engine import AlertEngine


def main():
    parser = argparse.ArgumentParser(description="Real-time platform monitoring")
    parser.add_argument("--platform", type=str, required=True, help="Platform ID")
    parser.add_argument("--interval", type=int, default=24, help="Monitoring interval (hours)")
    parser.add_argument("--threshold", type=float, default=0.58, help="Alert threshold")
    parser.add_argument("--once", action="store_true", help="Run once and exit")

    args = parser.parse_args()

    computer = LFIComputer()
    tracker = CoherenceTracker(
        alert_threshold=args.threshold,
        monitoring_interval_hours=args.interval,
    )
    alert_engine = AlertEngine()

    tracker.register_platform(args.platform)

    print(f"Starting monitoring for platform: {args.platform}")
    print(f"Alert threshold: LFI = {args.threshold}")
    print("-" * 50)

    if args.once:
        result = computer.compute()
        alert = alert_engine.check(args.platform, result.lfi, result.intervention_recommendation)
        print(f"LFI: {result.lfi:.4f} [{result.status}]")
        print(f"Recommendation: {result.intervention_recommendation}")
        if alert:
            print(f"⚠️ ALERT: {alert.message}")
    else:
        iteration = 0
        try:
            while True:
                iteration += 1
                result = computer.compute()
                tracker.update(
                    args.platform,
                    result.lfi,
                    result.status,
                    {
                        "nifp": result.nifp,
                        "dhct": result.dhct,
                        "rkt": result.rkt,
                        "msc": result.msc,
                        "icfd": result.icfd,
                        "ntii": result.ntii,
                    },
                    result.days_to_failure,
                    result.intervention_recommendation,
                )
                alert = alert_engine.check(args.platform, result.lfi, result.intervention_recommendation)

                status = tracker.get_platform_status(args.platform)
                print(f"[{iteration}] LFI: {result.lfi:.4f} [{result.status}] | Trend: {status.trend}")

                if alert:
                    print(f"⚠️ ALERT [{alert.severity}]: {alert.message}")
                    print(f"   Action: {alert.recommendation}")

                time.sleep(args.interval * 3600)
        except KeyboardInterrupt:
            print("\nMonitoring stopped.")


if __name__ == "__main__":
    main()
