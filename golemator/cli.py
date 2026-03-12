"""
Command-line interface for Golemator — synthetic NER training data generator.
"""

import argparse
import sys

from golemator.utils.file_ops import load_yaml
from golemator.utils.utils import save_df_as
from golemator.utils.enums import DefaultFiles, DefaultFolders, OutputFormats
from golemator.generator.ner_generator import NerDataGenerator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="golemator",
        description="Generate synthetic NER training data from document templates.",
    )
    parser.add_argument(
        "--config",
        required=True,
        metavar="CONFIG_YAML",
        help="Path to the YAML configuration file.",
    )
    parser.add_argument(
        "--output",
        default=DefaultFolders.SAVE_FOLDER,
        metavar="OUTPUT_DIR",
        help=f"Directory where the dataset will be saved (default: {DefaultFolders.SAVE_FOLDER}).",
    )
    parser.add_argument(
        "--format",
        default=OutputFormats.PARQUET,
        choices=[f.value for f in OutputFormats if f != OutputFormats.TIMESTAMP_FORMAT],
        metavar="FORMAT",
        help="Output format: parquet (default) or csv.",
    )
    parser.add_argument(
        "--name",
        default=DefaultFiles.GENERATED_DATASET,
        metavar="FILENAME",
        help=f"Base name for the output file (default: {DefaultFiles.GENERATED_DATASET}).",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    config = load_yaml(args.config)
    if config is None:
        print(f"Error: could not load config from '{args.config}'", file=sys.stderr)
        sys.exit(1)

    generator = NerDataGenerator(config)
    df = generator.generate()

    save_df_as(
        df,
        file_path=args.output,
        file_name=args.name,
        file_format=args.format,
    )
    print(f"Dataset saved to '{args.output}/' ({args.format} format, {len(df)} rows).")


if __name__ == "__main__":
    main()
