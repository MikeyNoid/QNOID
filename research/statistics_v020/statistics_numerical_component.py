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
