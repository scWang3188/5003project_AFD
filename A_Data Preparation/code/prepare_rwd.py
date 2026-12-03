"""Prepare the Claims and DBLP subsets of the authors' RWD benchmark."""

import argparse
import csv
import hashlib
import shutil
import tempfile
from collections import Counter
from itertools import permutations
from pathlib import Path
from urllib.request import Request, urlopen

SOURCE = "https://zenodo.org/records/8098909"
DATASETS = {
    "claims.csv": {"rows": 97231, "columns": 13, "pfd": 2, "afd": 2},
    "dblp10k.csv": {"rows": 10000, "columns": 34, "pfd": 75, "afd": 2},
}
CHECKSUMS = {
    "claims.csv": "0e933659996d859144ae45e9c6fdd7be",
    "dblp10k.csv": "4d9e63e1ace2166a11bcc81103d93328",
    "ground_truth.csv": "0a44bb6e5aa445f8c37125f52aab4ff2",
}
CLAIMS_RENAMES = {"Airport Code": "AirportCode", "Airport Name": "AirportName"}
CLAIMS_DESCRIPTIONS = {
    "Claim Number": "TSA claim identifier",
    "Date Received": "Date the claim was received",
    "Incident Date": "Date of the reported incident",
    "AirportCode": "Reported airport code",
    "AirportName": "Reported airport name",
    "Airline Name": "Reported airline name",
    "Claim Type": "Reported category of the claim",
    "Claim Site": "Reported location category of the incident",
    "Item": "Property described in the claim",
    "Claim Amount": "Amount requested as recorded in the source",
    "Status": "Recorded status of the claim",
    "Close Amount": "Amount recorded at claim closure",
    "Disposition": "Recorded resolution of the claim",
}
DBLP_FIELDS = {
    "type": "Publication type",
    "author": "Publication author field",
    "editor": "Publication editor field",
    "title": "Publication title",
    "booktitle": "Abbreviated venue title",
    "booktitlefull": "Full venue title",
    "year": "Publication year",
    "address": "Publication address field",
    "journal": "Abbreviated journal title",
    "journalfull": "Full journal title",
    "publisher": "Publication publisher",
    "series": "Publication series",
    "id": "Publication record identifier",
    "key": "Publication record key",
}
DBLP_PAIR_FIELDS = {
    "sameentity": "Source indicator for whether the two entities match",
    "samename": "Source indicator for whether the two names match",
    "author1": "Author name on side 1 of the record pair",
    "author2": "Author name on side 2 of the record pair",
    "key1": "Record key on side 1 of the record pair",
    "key2": "Record key on side 2 of the record pair",
}
CANDIDATE_FIELDS = [
    "table", "lhs", "rhs", "n_complete_rows", "n_conflicting_lhs_values",
    "is_exact_fd", "is_design_fd", "label",
]
DICTIONARY_FIELDS = [
    "table", "column", "raw_column", "description", "storage_type",
    "missing_count", "distinct_nonmissing_count",
]
SUMMARY_FIELDS = [
    "table", "rows", "columns", "ordered_pairs", "no_overlap_pairs",
    "testable_pairs", "exact_pairs", "evaluation_candidates",
    "design_exact_fds", "design_approximate_fds", "negatives",
]


def verify_source(path):
    with path.open("rb") as source:
        checksum = hashlib.file_digest(source, "md5").hexdigest()
    if checksum != CHECKSUMS[path.name]:
        raise ValueError(f"{path} differs from the published Zenodo file.")


def fetch_sources(raw_dir, names):
    raw_dir.mkdir(parents=True, exist_ok=True)
    for name in (*names, "ground_truth.csv"):
        path = raw_dir / name
        if not path.exists():
            print(f"Downloading {name}", flush=True)
            request = Request(f"{SOURCE}/files/{name}?download=1")
            with tempfile.TemporaryDirectory(dir=raw_dir) as temp:
                pending = Path(temp) / name
                with urlopen(request, timeout=60) as response, pending.open("wb") as file:
                    shutil.copyfileobj(response, file)
                verify_source(pending)
                pending.replace(path)
        verify_source(path)


def read_annotations(path, names):
    by_table = {name: set() for name in names}
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not {"table", "lhs", "rhs"}.issubset(reader.fieldnames or []):
            raise ValueError("ground_truth.csv requires table, lhs, and rhs.")
        for row in reader:
            if row["table"] in by_table:
                by_table[row["table"]].add((row["lhs"], row["rhs"]))
    return by_table


def read_relation(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        header = next(reader, [])
        aliases = CLAIMS_RENAMES if path.name == "claims.csv" else {}
        columns = [aliases.get(column, column) for column in header]
        if not columns or any(not column for column in columns):
            raise ValueError(f"{path.name}: empty column name or missing header.")
        if len(columns) != len(set(columns)):
            raise ValueError(f"{path.name}: duplicate column names.")
        rows = []
        for row in reader:
            if len(row) != len(columns):
                raise ValueError(f"{path.name}: incorrect field count at line {reader.line_num}.")
            rows.append(tuple(value if value.strip() else "" for value in row))
    return header, columns, rows


def pair_statistics(lhs, rhs):
    # Track the first observed RHS per LHS and all LHS values that conflict.
    first_rhs = {}
    conflicting_lhs = set()
    complete_rows = 0
    for left, right in zip(lhs, rhs):
        if left and right:
            complete_rows += 1
            if first_rhs.setdefault(left, right) != right:
                conflicting_lhs.add(left)
    return complete_rows, len(conflicting_lhs)


def attribute_description(table, column):
    if table == "claims.csv":
        return CLAIMS_DESCRIPTIONS[column]
    if column in DBLP_PAIR_FIELDS:
        return DBLP_PAIR_FIELDS[column]
    return f"{DBLP_FIELDS[column[2:]]} on side {column[1]} of the record pair"


def write_records(path, fields, records):
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def prepare_table(raw_dir, staging, table, design_fds):
    path = raw_dir / table
    verify_source(path)
    raw_header, columns, rows = read_relation(path)
    expected = DATASETS[table]
    if (len(rows), len(columns)) != (expected["rows"], expected["columns"]):
        raise ValueError(f"{table}: unexpected number of rows or columns.")
    pairs = set(permutations(columns, 2))
    if invalid := design_fds - pairs:
        raise ValueError(f"{table}: annotated columns do not match: {sorted(invalid)}")

    values = dict(zip(columns, zip(*rows)))
    candidates = []
    counts = Counter()
    for lhs, rhs in sorted(pairs):
        n_complete, n_conflicting = pair_statistics(values[lhs], values[rhs])
        is_design = (lhs, rhs) in design_fds
        if n_complete == 0 and is_design:
            raise ValueError(f"{table}: annotated pair {lhs} -> {rhs} has no complete rows.")
        if n_complete == 0:
            counts["no_overlap_pairs"] += 1
            continue
        if n_conflicting == 0:
            counts["exact_pairs"] += 1
            counts["design_exact_fds"] += int(is_design)
        else:
            counts["design_approximate_fds"] += int(is_design)
        candidates.append({
            "table": table, "lhs": lhs, "rhs": rhs, "n_complete_rows": n_complete,
            "n_conflicting_lhs_values": n_conflicting, "is_exact_fd": int(n_conflicting == 0),
            "is_design_fd": int(is_design), "label": int(bool(n_conflicting) and is_design),
        })
    evaluation = [row for row in candidates if not row["is_exact_fd"]]
    if (counts["design_exact_fds"], counts["design_approximate_fds"]) != (
        expected["pfd"], expected["afd"]
    ):
        raise ValueError(f"{table}: design FD counts differ from paper Table 3: {dict(counts)}.")

    with (staging / "clean" / table).open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(columns)
        writer.writerows(rows)

    dictionary = []
    for raw_column, column in zip(raw_header, columns):
        frequencies = Counter(values[column])
        missing = frequencies.pop("", 0)
        dictionary.append({
            "table": table, "column": column, "raw_column": raw_column,
            "description": attribute_description(table, column), "storage_type": "text",
            "missing_count": missing, "distinct_nonmissing_count": len(frequencies),
        })
    summary = {
        "table": table, "rows": len(rows), "columns": len(columns),
        "ordered_pairs": len(pairs), "no_overlap_pairs": counts["no_overlap_pairs"],
        "testable_pairs": len(candidates), "exact_pairs": counts["exact_pairs"],
        "evaluation_candidates": len(evaluation),
        "design_exact_fds": counts["design_exact_fds"],
        "design_approximate_fds": counts["design_approximate_fds"],
        "negatives": len(evaluation) - counts["design_approximate_fds"],
    }
    return candidates, evaluation, dictionary, summary


def prepare(raw_dir, output, names):
    annotation_path = raw_dir / "ground_truth.csv"
    verify_source(annotation_path)
    annotations = read_annotations(annotation_path, names)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        staging = Path(temp)
        (staging / "clean").mkdir()
        results = [prepare_table(raw_dir, staging, name, annotations[name]) for name in names]
        all_pairs, evaluation, dictionary, summaries = zip(*results)
        write_records(staging / "candidate_audit.csv", CANDIDATE_FIELDS,
                      (record for table in all_pairs for record in table))
        write_records(staging / "candidate_fds.csv", CANDIDATE_FIELDS,
                      (record for table in evaluation for record in table))
        write_records(staging / "data_dictionary.csv", DICTIONARY_FIELDS,
                      (record for table in dictionary for record in table))
        write_records(staging / "dataset_summary.csv", SUMMARY_FIELDS, summaries)
        # Stage all outputs before publishing the new directory.
        published = staging / "published"
        published.mkdir()
        for name in ("clean", "candidate_audit.csv", "candidate_fds.csv",
                     "data_dictionary.csv", "dataset_summary.csv"):
            (staging / name).rename(published / name)
        if output.exists():
            raise FileExistsError(f"{output} already exists. Choose a fresh --output directory.")
        published.rename(output)
    return summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument("--output", type=Path, default=Path("data/prepared"))
    parser.add_argument("--tables", nargs="+", choices=tuple(DATASETS), default=tuple(DATASETS))
    parser.add_argument("--download", action="store_true", help="Fetch missing Zenodo files.")
    args = parser.parse_args()
    names = tuple(dict.fromkeys(args.tables))
    try:
        if args.output.exists():
            raise FileExistsError(f"{args.output} already exists. Choose a fresh --output directory.")
        if args.download:
            fetch_sources(args.raw_dir, names)
        summaries = prepare(args.raw_dir, args.output, names)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Preparation failed: {error}\n")
    for row in summaries:
        print(f"{row['table']}: {row['evaluation_candidates']} candidates, "
              f"{row['design_approximate_fds']} positives.")
    print(f"Prepared files: {args.output.resolve()}")


if __name__ == "__main__":
    main()

