"""Local, non-normative runtime measurement for the frozen benchmark."""

from time import perf_counter

from spectra import run_benchmark


def main() -> None:
    started = perf_counter()
    run_benchmark()
    elapsed = perf_counter() - started
    print(f"SPECTRA benchmark completed in {elapsed:.3f} seconds on this host")
    print("Runtime varies by machine and is not stored as a project result.")


if __name__ == "__main__":
    main()
