#!/usr/bin/env python
"""Framework performance benchmarking."""

import argparse
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ion_logic.core.lfi import LFIComputer
from ion_logic.core.nifp import NIFPDescriptor
from ion_logic.core.dhct import DHCTDescriptor
from ion_logic.core.rkt import RKTDescriptor


def benchmark_lfi(n_iterations: int = 1000):
    """Benchmark LFI computation speed."""
    computer = LFIComputer()

    start = time.time()
    for _ in range(n_iterations):
        result = computer.compute()
    elapsed = time.time() - start

    print(f"LFI Computation: {n_iterations} iterations in {elapsed:.3f}s")
    print(f"  Average: {elapsed / n_iterations * 1000:.3f} ms per computation")
    return elapsed


def benchmark_descriptors(n_iterations: int = 10000):
    """Benchmark individual descriptor computation."""
    nifp_desc = NIFPDescriptor()
    dhct_desc = DHCTDescriptor()
    rkt_desc = RKTDescriptor()

    start = time.time()
    for _ in range(n_iterations):
        nifp_desc.compute(1.0, 0.1, 10.0)
    nifp_time = time.time() - start

    start = time.time()
    for _ in range(n_iterations):
        dhct_desc.compute(1, 1, 1.0, 165.0)
    dhct_time = time.time() - start

    start = time.time()
    for _ in range(n_iterations):
        rkt_desc.compute(0.05)
    rkt_time = time.time() - start

    print(f"\nDescriptor Benchmark ({n_iterations} iterations):")
    print(f"  NIFP: {nifp_time:.3f}s ({nifp_time / n_iterations * 1000:.3f} ms)")
    print(f"  DHCT: {dhct_time:.3f}s ({dhct_time / n_iterations * 1000:.3f} ms)")
    print(f"  RKT:  {rkt_time:.3f}s ({rkt_time / n_iterations * 1000:.3f} ms)")


def main():
    parser = argparse.ArgumentParser(description="ION-Logic benchmark")
    parser.add_argument("--iterations", type=int, default=1000, help="Number of iterations")
    parser.add_argument("--all", action="store_true", help="Run all benchmarks")

    args = parser.parse_args()

    print("=" * 50)
    print("ION-Logic Performance Benchmark")
    print("=" * 50)

    benchmark_lfi(args.iterations)

    if args.all:
        benchmark_descriptors(args.iterations * 10)


if __name__ == "__main__":
    main()
