"""
QNOID Statistical Verifier v0.2.0
Consolidated historical statistical verifier.

Historical dataset: Experiments 005-009.
Local integrity and statistical consistency verification.
Does not independently authenticate IBM provenance.
"""

from pathlib import Path
from collections import Counter
from math import fsum, sqrt, erfc, isclose, isfinite
from statistics import NormalDist
import hashlib
import json
import math
import re

VERIFIER_VERSION = "0.2.0"
DEVELOPMENT_STATUS = "integrated_pending_regression"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError('Invalid JSON constant: ' + value)


def exact_keys(obj, expected, label):
    require(isinstance(obj, dict), label + ': Expected object')
    require(set(obj) == set(expected), label + ': Unexpected or missing fields')


def finite_number(value, label):
    require(type(value) in (int, float) and math.isfinite(value), label + ': Invalid numeric value')


def exact_identities(actual, expected, label):
    counts = Counter(actual)
    duplicates = [key for key, count in counts.items() if count > 1]
    require(not duplicates, label + ': Duplicate identities: ' + str(duplicates))
    require(set(actual) == set(expected), label + ': Missing or unexpected identities')


def validate_structure(report):
    exact_keys(report, {'analysis_software_sha256', 'default_comparisons', 'evidence', 'experiments', 'exploratory_random_comparisons', 'limitations', 'methodology', 'python_version', 'scipy_version', 'software', 'summary', 'verifier_sha256', 'version'}, 'Report')
    experiments = {f'{number:03d}' for number in range(5, 10)}
    expected_default = {(exp, 'default') for exp in experiments}
    expected_random = {(f'{number:03d}', 'random') for number in range(5, 9)}
    expected_random.update({('009', f'random_{number:02d}') for number in range(1, 6)})
    expected_random.add(('009', 'random_mean'))
    for field in ('experiments', 'evidence', 'default_comparisons', 'exploratory_random_comparisons'):
        require(isinstance(report[field], list), field + ': Expected list')
    exact_identities([e['experiment'] for e in report['experiments']], experiments, 'Experiments')
    print('EXPERIMENT IDENTITIES: PASS 5/5')
    exact_identities([e['experiment'] for e in report['evidence']], experiments, 'Evidence')
    print('EVIDENCE IDENTITIES: PASS 5/5')
    group_count = 0
    for experiment in report['experiments']:
        exact_keys(experiment, {'experiment', 'backend', 'job_id', 'groups', 'relative_default_improvement_percent'}, 'Experiment')
        exp = experiment['experiment']
        expected_backend = 'ibm_fez' if exp in ('005', '006') else 'ibm_kingston'
        require(experiment['backend'] == expected_backend, 'Backend mismatch: ' + exp)
        groups = {'best', 'default', 'worst'}
        if exp == '009':
            groups.update({f'random_{number:02d}' for number in range(1, 6)})
        else:
            groups.add('random')
        exact_keys(experiment['groups'], groups, 'Groups ' + exp)
        finite_number(experiment['relative_default_improvement_percent'], 'Relative improvement ' + exp)
        for name, group in experiment['groups'].items():
            exact_keys(group, {'score', 'sampling_variance'}, exp + ' ' + name)
            finite_number(group['score'], 'Witness score')
            finite_number(group['sampling_variance'], 'Sampling variance')
            require(-2 <= group['score'] <= 2, 'Witness score outside valid range')
            require(group['sampling_variance'] >= 0, 'Negative sampling variance')
            group_count += 1
    require(group_count == 24, 'Incorrect group count')
    print('BACKEND IDENTITIES: PASS 5/5')
    print('EXACT GROUP STRUCTURES: PASS 24/24')
    families = {'default_comparisons': expected_default, 'exploratory_random_comparisons': expected_random}
    for family, expected in families.items():
        rows = report[family]
        for row in rows:
            exact_keys(row, {'experiment', 'comparison', 'difference', 'se', 'z', 'p', 'lower', 'upper', 'holm_p'}, family)
            for field in ('difference', 'se', 'z', 'p', 'lower', 'upper', 'holm_p'):
                finite_number(row[field], field)
            require(row['se'] > 0, 'Invalid standard error')
            require(0 <= row['p'] <= 1, 'Invalid p-value')
            require(0 <= row['holm_p'] <= 1, 'Invalid Holm p-value')
            require(row['holm_p'] >= row['p'], 'Adjusted p-value below raw p-value')
            require(row['lower'] <= row['difference'] <= row['upper'], 'Invalid confidence interval')
        actual = [(row['experiment'], row['comparison']) for row in rows]
        exact_identities(actual, expected, family)
        print(family.upper() + ': PASS', f'{len(actual)}/{len(expected)}')
    print('COMPARISON FIELD VALIDATION: PASS')
    print('NUMERIC TYPE AND RANGE VALIDATION: PASS')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate_metadata(report, root, trusted):
    expected_software = {'software': 'QNOID Statistical Analysis Tool', 'version': '0.1.0', 'python_version': '3.14.11 (tags/v3.14.11:28de0e3, Dec  8 2026, 12:52:58) [MSC v.1944 64 bit (AMD64)]', 'scipy_version': '1.18.1', 'analysis_software_sha256': 'b3f400093169f276d5648dec54ef2475d7d8627f2241ab11ddac3a2a82b61c09', 'verifier_sha256': '56ec36315bfaf0ab7691c521c636d77e5d05fed899e27563377fc8196f894aa4'}
    for field, expected in expected_software.items():
        require(report[field] == expected, 'Software metadata mismatch: ' + field)
    print('SOFTWARE METADATA: PASS 6/6')
    software_files = {'qnoid_statistics_v010.py': 'analysis_software_sha256', 'qnoid_science_verify_v030.py': 'verifier_sha256'}
    for filename, field in software_files.items():
        local = (root / filename).read_bytes()
        require(digest(local) == report[field] and local == trusted[filename], 'Software fingerprint mismatch: ' + filename)
    print('SOFTWARE FILE FINGERPRINTS: PASS 2/2')
    methodology = {'alpha': 0.05, 'analysis_type': 'retrospective', 'confidence_intervals': 'unadjusted', 'confidence_level': 0.95, 'correction_families': 'default and random separately', 'multiple_comparisons': 'Holm', 'test': 'two-sided approximate normal test'}
    require(report['methodology'] == methodology, 'Methodology metadata mismatch')
    print('METHODOLOGY METADATA: PASS 7/7')
    limitations = ['Assumes independent measurement sampling.', 'Normal approximation may be imperfect near boundaries.', 'Hardware drift and measurement dependence are not modelled.', 'Repeated calibration conditions limit generalisability.', 'Random mean applies only to the sampled control pairs.', 'Analysis choices were retrospective, not preregistered.', 'Local verification does not authenticate IBM provenance.', 'No correction jointly across both comparison families.']
    require(report['limitations'] == limitations, 'Scientific limitations mismatch')
    print('SCIENTIFIC LIMITATIONS: PASS 8/8')
    timestamps = {'005': '20261221T163244584214Z', '006': '20261221T171624254685Z', '007': '20261221T174218577103Z', '008': '20261221T205516013159Z', '009': '20261221T212325500377Z'}
    jobs = {'005': 'dckl9bm3bgfs73dqj2qg', '006': 'dckltqhkg2os73emj2qg', '007': 'dckm9ve3bgfs73dqki90', '008': 'dckp4dhkg2os73emn4h0', '009': 'dckphjss3rfc73bcl510'}
    evidence_map = {entry['experiment']: entry for entry in report['evidence']}
    experiment_map = {entry['experiment']: entry for entry in report['experiments']}
    require(len(report['evidence']) == len(evidence_map) == 5 and set(evidence_map) == set(timestamps), 'Evidence identity mismatch')
    require(len(report['experiments']) == len(experiment_map) == 5 and set(experiment_map) == set(timestamps), 'Experiment identity mismatch')
    verified = 0
    seen = set()
    for exp, timestamp in timestamps.items():
        prefix = f'experiment_{exp}'
        plan_name = f'{prefix}_plan_{timestamp}.json'
        job_name = f'{prefix}_job_{timestamp}.json'
        results_name = f'{prefix}_reconstructed_results.json' if exp == '005' else f'{prefix}_results_{timestamp}.json'
        expected_files = {plan_name, job_name, results_name}
        if exp == '005':
            expected_files.add('experiment_005_recovered_raw.json')
        evidence = evidence_map[exp]
        experiment = experiment_map[exp]
        require(set(evidence) == {'experiment', 'scientific_verification', 'sha256'}, 'Unexpected evidence fields: ' + exp)
        require(evidence['scientific_verification'] is True, 'Invalid scientific verification status: ' + exp)
        require(isinstance(evidence['sha256'], dict) and set(evidence['sha256']) == expected_files, 'Evidence membership mismatch: ' + exp)
        for filename, fingerprint in evidence['sha256'].items():
            require(filename not in seen, 'Duplicate evidence filename')
            seen.add(filename)
            require(isinstance(fingerprint, str) and re.fullmatch('[0-9a-f]{64}', fingerprint) is not None, 'Invalid evidence fingerprint format')
            require(filename in trusted, 'Evidence missing from trusted checkpoint')
            local = (root / filename).read_bytes()
            require(local == trusted[filename] and digest(local) == fingerprint, 'Evidence fingerprint mismatch: ' + filename)
            verified += 1
        plan = json.loads(trusted[plan_name])
        job = json.loads(trusted[job_name])
        results = json.loads(trusted[results_name])
        backend = 'ibm_fez' if exp in ('005', '006') else 'ibm_kingston'
        require(experiment['backend'] == backend and plan['backend'] == backend, 'Backend identity mismatch: ' + exp)
        require(plan['experiment'] == exp, 'Plan experiment identity mismatch: ' + exp)
        require(experiment['job_id'] == jobs[exp] and job['job_id'] == jobs[exp] and (results['job_id'] == jobs[exp]), 'Hardware job identity mismatch: ' + exp)
        require(job['plan'] == plan_name, 'Job plan reference mismatch: ' + exp)
        print('EXP', exp, '| EVIDENCE:', len(expected_files), '| METADATA: PASS')
    require(verified == 16 and len(seen) == 16, 'Unexpected evidence total')
    print('EXACT EVIDENCE MEMBERSHIP: PASS 16/16')
    print('HARDWARE JOB IDENTITIES: PASS 5/5')
    print('PROCESSOR IDENTITIES: PASS 5/5')
    print('SCIENTIFIC VERIFICATION FLAGS: PASS 5/5')


def independent_group(group):
    scores = []
    variances = []
    for basis in ('X', 'Z'):
        measurement = group[basis]
        bits = measurement['bitstrings']
        n = len(bits)
        require(n == 1000, 'Unexpected shot count')
        require(all((bit in ('00', '01', '10', '11') for bit in bits)), 'Invalid measurement bitstring')
        require(dict(Counter(bits)) == measurement['counts'], 'Raw measurement counts mismatch')
        outcomes = [1 if bit in ('00', '11') else -1 for bit in bits]
        average = fsum(outcomes) / n
        variance = fsum(((value - average) ** 2 for value in outcomes)) / (n - 1)
        scores.append(average)
        variances.append(variance / n)
    return (fsum(scores), fsum(variances))


def independent_comparison(exp, label, best, control):
    difference = best[0] - control[0]
    se = sqrt(best[1] + control[1])
    require(se > 0, 'Zero standard error')
    p = erfc(abs(difference / se) / sqrt(2))
    return {'experiment': exp, 'comparison': label, 'difference': difference, 'p': p}


def independent_holm(rows):
    ordered = sorted(rows, key=lambda row: row['p'])
    m = len(ordered)
    for rank, row in enumerate(ordered):
        row['holm_p'] = min(1.0, max(((m - j) * ordered[j]['p'] for j in range(rank + 1))))
    return sum((row['holm_p'] < 0.05 and row['difference'] > 0 for row in ordered))


def finite_float(value):
    number = float(value)

    require(
        math.isfinite(number),
        "Non-finite JSON number: " + value
    )

    return number


def strict_load(data):
    return json.loads(
        data,
        object_pairs_hook=unique_object,
        parse_constant=reject_constant,
        parse_float=finite_float
    )


def validate_numerical(report, trusted):

    groups_by_experiment = {}
    relative_values = []

    group_checks = 0
    relative_checks = 0
    comparison_checks = 0
    numeric_checks = 0
    measurement_count = 0

    experiments = {
        entry["experiment"]: entry
        for entry in report["experiments"]
    }

    for number in range(5, 10):

        exp = f"{number:03d}"

        files = [
            filename
            for filename in trusted
            if filename.startswith(f"experiment_{exp}_")
            and "results" in filename
            and filename.endswith(".json")
        ]

        require(
            len(files) == 1,
            "Ambiguous trusted results: " + exp
        )

        data = strict_load(trusted[files[0]])

        recorded = experiments[exp]
        measurements = data["measurements"]

        require(
            set(measurements) == set(recorded["groups"]),
            "Measurement group mismatch: " + exp
        )

        groups = {}

        for name, group in measurements.items():

            require(
                set(group) == {"X", "Z"},
                "Measurement basis mismatch"
            )

            for basis in ("X", "Z"):

                measurement = group[basis]
                bits = measurement["bitstrings"]

                require(
                    isinstance(bits, list)
                    and len(bits) == 1000,
                    "Unexpected measurement count"
                )

                require(
                    all(
                        bit in ("00", "01", "10", "11")
                        for bit in bits
                    ),
                    "Invalid raw bitstring"
                )

                require(
                    dict(Counter(bits)) ==
                    measurement["counts"],
                    "Raw measurement counts mismatch"
                )

                measurement_count += len(bits)

            score, variance = independent_group(group)

            require(
                isclose(
                    score,
                    recorded["groups"][name]["score"],
                    rel_tol=0,
                    abs_tol=1e-10
                ),
                f"Score mismatch: {exp} {name}"
            )

            require(
                isclose(
                    variance,
                    recorded["groups"][name]["sampling_variance"],
                    rel_tol=0,
                    abs_tol=1e-10
                ),
                f"Variance mismatch: {exp} {name}"
            )

            groups[name] = (score, variance)
            group_checks += 1

        groups_by_experiment[exp] = groups

        baseline = groups["default"][0]

        require(
            baseline != 0,
            "Zero default witness score"
        )

        relative = (
            (groups["best"][0] - baseline)
            / baseline * 100
        )

        recorded_relative = (
            recorded["relative_default_improvement_percent"]
        )

        finite_number(
            recorded_relative,
            "Relative improvement " + exp
        )

        require(
            isclose(
                relative,
                recorded_relative,
                rel_tol=1e-9,
                abs_tol=1e-10
            ),
            "Relative improvement mismatch: " + exp
        )

        relative_values.append(relative)
        relative_checks += 1

        print(
            "EXP", exp,
            "| GROUPS:", len(groups),
            "| RELATIVE IMPROVEMENT:",
            f"{relative:.8f}%",
            "| PASS"
        )

    critical = NormalDist().inv_cdf(0.975)

    significant = {}

    for family in (
        "default_comparisons",
        "exploratory_random_comparisons"
    ):

        rows = report[family]
        calculated_rows = []

        for row in rows:

            exp = row["experiment"]
            label = row["comparison"]

            groups = groups_by_experiment[exp]
            best = groups["best"]

            if label == "random_mean":

                controls = [
                    value
                    for name, value in groups.items()
                    if name.startswith("random_")
                ]

                k = len(controls)

                require(
                    k == 5,
                    "Unexpected random control count"
                )

                control = (
                    fsum(v[0] for v in controls) / k,
                    fsum(v[1] for v in controls) / k**2
                )

            else:
                control = groups[label]

            difference = best[0] - control[0]
            se = sqrt(best[1] + control[1])

            require(
                se > 0,
                "Invalid independent standard error"
            )

            z = difference / se
            p = erfc(abs(z) / sqrt(2))

            calculated = {
                "difference": difference,
                "se": se,
                "z": z,
                "p": p,
                "lower": difference - critical * se,
                "upper": difference + critical * se
            }

            for field, value in calculated.items():

                finite_number(row[field], field)

                require(
                    isclose(
                        value,
                        row[field],
                        rel_tol=1e-9,
                        abs_tol=1e-15
                    ),
                    f"Mismatch: {exp} {label} {field}"
                )

                numeric_checks += 1

            calculated_rows.append(calculated)
            comparison_checks += 1

        order = sorted(
            range(len(rows)),
            key=lambda i: calculated_rows[i]["p"]
        )

        m = len(rows)
        positive = 0

        for rank, index in enumerate(order):

            adjusted = min(
                1.0,
                max(
                    (m - j)
                    * calculated_rows[order[j]]["p"]
                    for j in range(rank + 1)
                )
            )

            finite_number(
                rows[index]["holm_p"],
                "Holm p-value"
            )

            require(
                isclose(
                    adjusted,
                    rows[index]["holm_p"],
                    rel_tol=1e-9,
                    abs_tol=1e-15
                ),
                "Holm correction mismatch"
            )

            numeric_checks += 1

            if (
                adjusted < 0.05
                and calculated_rows[index]["difference"] > 0
            ):
                positive += 1

        significant[family] = positive

        print(
            family,
            "| COMPARISONS:", len(rows),
            "| SIGNIFICANT POSITIVE:", positive,
            "| PASS"
        )

    expected_summary = {
        "verified_experiments": len(groups_by_experiment),
        "default_comparisons":
            len(report["default_comparisons"]),
        "random_comparisons":
            len(report["exploratory_random_comparisons"]),
        "significant_positive_default":
            significant["default_comparisons"],
        "significant_positive_random":
            significant["exploratory_random_comparisons"],
        "mean_relative_default_improvement_percent":
            fsum(relative_values) / len(relative_values)
    }

    summary = report["summary"]

    require(
        isinstance(summary, dict)
        and set(summary) == set(expected_summary),
        "Summary field mismatch"
    )

    summary_checks = 0

    for field, expected in expected_summary.items():

        actual = summary[field]

        if type(expected) is int:

            require(
                type(actual) is int
                and actual == expected,
                "Summary mismatch: " + field
            )

        else:

            finite_number(actual, field)

            require(
                isclose(
                    actual,
                    expected,
                    rel_tol=1e-9,
                    abs_tol=1e-10
                ),
                "Summary mismatch: " + field
            )

        summary_checks += 1

        print("SUMMARY", field, "| PASS")

    require(group_checks == 24, "Incorrect group total")
    require(relative_checks == 5, "Incorrect relative total")
    require(comparison_checks == 15, "Incorrect comparison total")
    require(numeric_checks == 105, "Incorrect numeric total")
    require(summary_checks == 6, "Incorrect summary total")
    require(measurement_count == 48000, "Incorrect shot total")

    return {
        "groups": group_checks,
        "relative_improvements": relative_checks,
        "comparisons": comparison_checks,
        "numeric_checks": numeric_checks,
        "summary_checks": summary_checks,
        "measurements": measurement_count,
        "significant_default":
            significant["default_comparisons"],
        "significant_random":
            significant["exploratory_random_comparisons"],
        "mean_relative_improvement":
            expected_summary[
                "mean_relative_default_improvement_percent"
            ]
    }


import argparse
import sys

TRUSTED_MANIFEST_SHA256 = (
    "5cf37a4a5ee447d81ec1a22fd84ee3c10f05cef38885b41aa269be83270a47c2"
)

HISTORICAL_REPORT_SHA256 = (
    "11d61a5ac7690b5fb836223d1fcba78f40f71088bd907acf92062c2348046904"
)

MANIFEST_FILENAME = (
    "qnoid_statistics_trusted_manifest_v010.json"
)


def load_trusted_inputs(root, manifest_path):

    manifest_bytes = manifest_path.read_bytes()

    require(
        digest(manifest_bytes) == TRUSTED_MANIFEST_SHA256,
        "Trusted manifest fingerprint mismatch"
    )

    manifest = strict_load(manifest_bytes)

    print("PINNED MANIFEST FINGERPRINT: PASS")

    trusted = {}

    for exp, files in manifest["evidence"].items():

        for filename, record in files.items():

            require(
                Path(filename).name == filename,
                "Unsafe evidence filename"
            )

            require(
                filename not in trusted,
                "Duplicate trusted evidence filename"
            )

            data = (root / filename).read_bytes()

            require(
                digest(data) == record["sha256"]
                and len(data) == record["bytes"],
                "Trusted evidence mismatch: " + filename
            )

            strict_load(data)

            trusted[filename] = data

        print(
            "TRUSTED EXP", exp,
            "| FILES:", len(files),
            "| PASS"
        )

    require(
        len(trusted) == 16,
        "Unexpected trusted evidence total"
    )

    print("TRUSTED EVIDENCE VERIFIED: 16/16")

    for filename, record in manifest["software"].items():

        require(
            Path(filename).name == filename,
            "Unsafe software filename"
        )

        require(
            filename not in trusted,
            "Duplicate trusted software filename"
        )

        data = (root / filename).read_bytes()

        require(
            digest(data) == record["sha256"]
            and len(data) == record["bytes"],
            "Trusted software mismatch: " + filename
        )

        trusted[filename] = data

    require(
        len(trusted) == 18,
        "Unexpected trusted input total"
    )

    print("TRUSTED SOFTWARE VERIFIED: 2/2")

    return manifest_bytes, trusted


def verify_report(root, report_path, manifest_path, mode):

    require(
        mode in ("historical", "candidate"),
        "Unsupported verification mode"
    )

    root = Path(root).resolve()
    report_path = Path(report_path).resolve()
    manifest_path = Path(manifest_path).resolve()

    print("QNOID STATISTICAL VERIFIER", VERIFIER_VERSION)
    print("VERIFICATION MODE:", mode)
    print("DATASET: Experiments 005-009")

    report_bytes = report_path.read_bytes()

    if mode == "historical":

        require(
            digest(report_bytes) == HISTORICAL_REPORT_SHA256,
            "Historical report fingerprint mismatch"
        )

        print("HISTORICAL REPORT FINGERPRINT: PASS")

    else:

        print("CANDIDATE REPORT SHA256:", digest(report_bytes))
        print("HISTORICAL REPORT FINGERPRINT REQUIRED: False")

    manifest_bytes, trusted = load_trusted_inputs(
        root,
        manifest_path
    )

    report = strict_load(report_bytes)

    print("STRICT REPORT JSON: PASS")

    print("\n=== STRUCTURAL VERIFICATION ===")

    validate_structure(report)

    print("\n=== METADATA VERIFICATION ===")

    validate_metadata(report, root, trusted)

    print("\n=== INDEPENDENT NUMERICAL VERIFICATION ===")

    results = validate_numerical(report, trusted)

    require(
        report_path.read_bytes() == report_bytes,
        "Report changed during verification"
    )

    require(
        manifest_path.read_bytes() == manifest_bytes,
        "Manifest changed during verification"
    )

    unchanged = sum(
        (root / filename).read_bytes() == original
        for filename, original in trusted.items()
    )

    require(
        unchanged == 18,
        "Trusted input changed during verification"
    )

    print("\n=== QNOID STATISTICAL VERIFICATION SUMMARY ===")
    print("GROUPS VERIFIED:", results["groups"])
    print("RELATIVE IMPROVEMENTS VERIFIED:", results["relative_improvements"])
    print("COMPARISONS VERIFIED:", results["comparisons"])
    print("COMPARISON NUMERIC CHECKS:", results["numeric_checks"])
    print("SUMMARY FIELDS VERIFIED:", results["summary_checks"])
    print("RAW MEASUREMENTS VERIFIED:", results["measurements"])
    print("SIGNIFICANT POSITIVE DEFAULT:", results["significant_default"])
    print("SIGNIFICANT POSITIVE RANDOM:", results["significant_random"])
    print("MEAN RELATIVE IMPROVEMENT:", results["mean_relative_improvement"])
    print("TRUSTED INPUTS UNCHANGED:", f"{unchanged}/18")
    print("REPORT UNCHANGED: True")
    print("MANIFEST UNCHANGED: True")
    print("IBM HARDWARE JOBS SUBMITTED: 0")
    print("INDEPENDENT IBM PROVENANCE AUTHENTICATED: False")
    print("STATISTICAL VERIFICATION: PASS")

    return results


def main(argv=None):

    parser = argparse.ArgumentParser(
        description="QNOID historical statistical evidence verifier"
    )

    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd()
    )

    parser.add_argument(
        "--report",
        type=Path,
        required=True
    )

    parser.add_argument(
        "--manifest",
        type=Path,
        default=Path(__file__).resolve().parent / MANIFEST_FILENAME
    )

    parser.add_argument(
        "--mode",
        choices=("historical", "candidate"),
        default="historical"
    )

    args = parser.parse_args(argv)

    try:

        verify_report(
            args.root,
            args.report,
            args.manifest,
            args.mode
        )

        return 0

    except Exception as error:

        print(
            "VERIFICATION FAILED:",
            type(error).__name__ + ":",
            str(error),
            file=sys.stderr
        )

        return 1


if __name__ == "__main__":
    raise SystemExit(main())
