import os
import time
import argparse
import logging
import sys


def setup_logging(data_dir):
    os.makedirs(data_dir, exist_ok=True)
    log_file = os.path.join(data_dir, "pipeline.log")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger("PHASE_2_PROCESSOR")


def main():
    parser = argparse.ArgumentParser(description="Phase 2: Interval Processor")
    parser.add_argument(
        "--interval",
        required=True,
        help="Frame interval to process (e.g. 0-100)"
    )
    parser.add_argument(
        "--data-dir",
        default="/data",
        help="Directory to read/write data"
    )

    args = parser.parse_args()
    logger = setup_logging(args.data_dir)

    logger.info(f"Starting Phase 2 for interval: {args.interval}")

    # Simulate processing
    time.sleep(3)

    # Write interval-specific output
    output_file = os.path.join(
        args.data_dir,
        f"phase_2_analyzed_{args.interval}.txt"
    )

    with open(output_file, "w") as f:
        f.write(f"Processed interval {args.interval}\n")
        f.write("Analysis result: OK")

    logger.info(f"Phase 2 complete for interval {args.interval}")
    logger.info(f"Output written to {output_file}")


if __name__ == "__main__":
    main()
