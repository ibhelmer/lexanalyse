# Copyright 2026 Ib Helmer Nielsen
# SPDX-License-Identifier: Apache-2.0
"""Command-line entry point for LexAnalyse."""
import argparse
import csv
from pathlib import Path
from analysis import frequencies, percentages, compare
from readers import read_document

def main():
    parser = argparse.ArgumentParser(description="Analyze character frequencies in local documents.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--encoding", default="auto")
    parser.add_argument("--mode", choices=["letters", "symbols"], default="letters")
    parser.add_argument("--case-sensitive", action="store_true")
    parser.add_argument("--reference", type=Path, action="append", default=[],
                        help="Reference language corpus; repeat for multiple languages.")
    parser.add_argument("--reference-encoding", default="auto")
    parser.add_argument("--csv", type=Path, help="Export all observed counts as UTF-8 CSV.")
    parser.add_argument("--plot", action="store_true", help="Display a comparative bar chart.")
    parser.add_argument("--top", type=int, default=30, help="Maximum characters in chart/table.")
    args = parser.parse_args()
    if args.top < 1:
        parser.error("--top must be positive.")
    try:
        text, encoding = read_document(args.file, args.encoding)
        counts = frequencies(text, args.mode, args.case_sensitive)
        if not counts:
            raise ValueError("No matching characters found. Scanned PDFs require OCR.")
        observed = percentages(counts)
        references = []
        print(f"Source: {args.file} | Encoding: {encoding} | Count: {sum(counts.values())}")
        for path in args.reference:
            ref, enc = read_document(path, args.reference_encoding)
            ref_counts = frequencies(ref, args.mode, args.case_sensitive)
            score = compare(counts, ref_counts)
            references.append((str(path), percentages(ref_counts), score))
            print(f"Reference: {path} ({enc}) | Distance: {score:.4f}")
        print(f"{'Character':<16}{'Count':>12}{'Percent':>12}")
        for char, count in counts.most_common(args.top):
            print(f"{repr(char):<16}{count:>12}{observed[char]:>11.2f}%")
        if args.csv:
            if args.csv.resolve() in {args.file.resolve(), *(p.resolve() for p in args.reference)}:
                raise ValueError("CSV output must not overwrite an input file.")
            with args.csv.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(["character", "code_point", "count", "percent"])
                for char, count in counts.most_common():
                    # repr prevents spreadsheet formula interpretation of symbols.
                    writer.writerow([repr(char), f"U+{ord(char):04X}", count, observed[char]])
        if args.plot:
            import matplotlib.pyplot as plt
            chars = [c for c, _ in counts.most_common(args.top)]
            series = [(str(args.file), observed)] + [(n, f) for n, f, _ in references]
            width = 0.8 / len(series)
            fig, ax = plt.subplots(figsize=(max(10, len(chars) * 0.45), 5))
            for i, (name, values) in enumerate(series):
                ax.bar([j + (i - (len(series)-1)/2)*width for j in range(len(chars))],
                       [values.get(c, 0) for c in chars], width, label=name)
            ax.set_xticks(range(len(chars)), [repr(c) for c in chars], rotation=45)
            ax.set_ylabel("Relative frequency (%)")
            ax.set_title("Character frequency comparison")
            ax.legend()
            fig.tight_layout()
            plt.show()
    except Exception as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
