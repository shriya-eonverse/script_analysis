import json
from collections import defaultdict

DATA_FILE = "data/tfi/structured_movies.json"
REPORT_FILE = "validation_report.json"

# Controlled vocabulary (allowed labels)
ALLOWED_INTERVAL_PATTERNS = {
    "identity_reveal",
    "emotional_turn",
    "danger_escalation",
    "death_shock"
}

ALLOWED_CLIMAX_TYPES = {
    "personal_resolution",
    "revenge_finish",
    "family_resolution",
    "social_resolution"
}

ALLOWED_HERO_MOTIVATIONS = {
    "personal",
    "justice",
    "love",
    "family",
    "social"
}

REQUIRED_FIELDS = [
    "title",
    "year",
    "interval_pattern",
    "climax_type",
    "hero_motivation",
    "flashback",
    "lowest_point"
]


def load_data():
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_film(film, index):
    errors = []
    warnings = []

    # 1️⃣ Required fields check
    for field in REQUIRED_FIELDS:
        if field not in film:
            errors.append(f"Missing field: {field}")

    if errors:
        return errors, warnings

    # 2️⃣ Label validation
    if film["interval_pattern"] not in ALLOWED_INTERVAL_PATTERNS:
        warnings.append(f"Unknown interval_pattern: {film['interval_pattern']}")

    if film["climax_type"] not in ALLOWED_CLIMAX_TYPES:
        warnings.append(f"Unknown climax_type: {film['climax_type']}")

    if film["hero_motivation"] not in ALLOWED_HERO_MOTIVATIONS:
        warnings.append(f"Unknown hero_motivation: {film['hero_motivation']}")

    # 3️⃣ Boolean validation
    if not isinstance(film["flashback"], bool):
        errors.append("flashback must be true/false")

    if not isinstance(film["lowest_point"], bool):
        errors.append("lowest_point must be true/false")

    return errors, warnings


def main():
    data = load_data()

    report = {
        "total_films": len(data),
        "valid_films": 0,
        "invalid_films": 0,
        "film_reports": []
    }

    label_stats = defaultdict(int)

    for i, film in enumerate(data):
        errors, warnings = validate_film(film, i)

        film_report = {
            "title": film.get("title", f"Film_{i}"),
            "errors": errors,
            "warnings": warnings
        }

        if errors:
            report["invalid_films"] += 1
        else:
            report["valid_films"] += 1

            # collect stats only for valid films
            label_stats[film["interval_pattern"]] += 1
            label_stats[film["climax_type"]] += 1
            label_stats[film["hero_motivation"]] += 1

        report["film_reports"].append(film_report)

    report["label_distribution"] = dict(label_stats)

    # Save report
    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=4)

    # Console summary
    print("\n===== DATASET VALIDATION SUMMARY =====")
    print(f"Total Films     : {report['total_films']}")
    print(f"Valid Films     : {report['valid_films']}")
    print(f"Invalid Films   : {report['invalid_films']}")
    print("Validation report saved -> validation_report.json")


if __name__ == "__main__":
    main()
