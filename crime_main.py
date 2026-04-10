import random
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import linear_sum_assignment
from collections import Counter

GRID_SIZE = 25


# Position
def random_position():
    return (random.randint(0, GRID_SIZE - 1), random.randint(0, GRID_SIZE - 1))


def get_unique_position(occupied):
    while True:
        pos = random_position()
        if pos not in occupied:
            occupied.add(pos)
            return pos


# Simulate one day
def generate_day():
    occupied = set()

    num_police = random.randint(3, 8)
    num_crimes = random.randint(1, 10)

    police_units = []
    crimes = []

    for i in range(num_police):
        police_units.append({
            "id": f"P{i+1}",
            "position": get_unique_position(occupied)
        })

    severity_1_count = 0

    for i in range(num_crimes):
        severity = random.randint(1, 3)

        if severity == 1:
            if severity_1_count < 2:
                severity_1_count += 1
            else:
                severity = random.randint(2, 3)

        crimes.append({
            "id": f"C{i+1}",
            "position": get_unique_position(occupied),
            "severity": severity   # 1 = Immediate, 2 = Priority, 3 = Routine
        })

    return police_units, crimes


# Distance
def manhattan_distance(pos1, pos2):
    x1, y1 = pos1
    x2, y2 = pos2
    return abs(x1 - x2) + abs(y1 - y2)


# Optimisation
def optimise_assignments(police_units, crimes):
    if not police_units or not crimes:
        return []

    cost_matrix = []

    for p in police_units:
        row = []
        for c in crimes:
            row.append(manhattan_distance(p["position"], c["position"]))
        cost_matrix.append(row)

    cost_matrix = np.array(cost_matrix)

    row_ind, col_ind = linear_sum_assignment(cost_matrix)

    assignments = []
    for r, c in zip(row_ind, col_ind):
        assignments.append({
            "police_id": police_units[r]["id"],
            "crime_id": crimes[c]["id"],
            "severity": crimes[c]["severity"],
            "distance": manhattan_distance(
                police_units[r]["position"],
                crimes[c]["position"]
            )
        })

    return assignments


# Strategy
def strategy_optimised(police_units, crimes):
    all_assignments = []
    remaining_police = police_units.copy()

    for severity_level in [1, 2, 3]:
        severity_crimes = [c for c in crimes if c["severity"] == severity_level]

        if not remaining_police or not severity_crimes:
            continue

        severity_assignments = optimise_assignments(remaining_police, severity_crimes)
        all_assignments.extend(severity_assignments)

        assigned_police_ids = {a["police_id"] for a in severity_assignments}
        remaining_police = [p for p in remaining_police if p["id"] not in assigned_police_ids]

    return all_assignments


# Daily statistics
def calculate_day_stats(police_units, crimes, assignments):
    assigned_crime_ids = {a["crime_id"] for a in assignments}
    missed_crimes = [c for c in crimes if c["id"] not in assigned_crime_ids]

    stats = {
        "num_police": len(police_units),
        "num_crimes": len(crimes),
        "num_assigned": len(assignments),
        "num_missed": len(missed_crimes),
        "missed_severity_1": sum(1 for c in missed_crimes if c["severity"] == 1),
        "missed_severity_2": sum(1 for c in missed_crimes if c["severity"] == 2),
        "missed_severity_3": sum(1 for c in missed_crimes if c["severity"] == 3),
        "assigned_severity_1": sum(1 for a in assignments if a["severity"] == 1),
        "assigned_severity_2": sum(1 for a in assignments if a["severity"] == 2),
        "assigned_severity_3": sum(1 for a in assignments if a["severity"] == 3),
    }

    return stats


# Grid plots for visualisation
def plot_grid(police_units, crimes, assignments, day_number=None):
    plt.figure(figsize=(9, 9))

    severity_colors = {
        1: "red",
        2: "orange",
        3: "green"
    }

    police_lookup = {p["id"]: p for p in police_units}
    crime_lookup = {c["id"]: c for c in crimes}

    for a in assignments:
        police = police_lookup[a["police_id"]]
        crime = crime_lookup[a["crime_id"]]

        px, py = police["position"]
        cx, cy = crime["position"]

        plt.plot([px, cx], [py, cy], linestyle="--", linewidth=1, color="black")

    for p in police_units:
        x, y = p["position"]
        plt.scatter(x, y, color="blue", s=120)
        plt.text(x + 0.2, y + 0.2, p["id"], fontsize=9)

    for c in crimes:
        x, y = c["position"]
        plt.scatter(x, y, color=severity_colors[c["severity"]], s=120)
        plt.text(x + 0.2, y + 0.2, c["id"], fontsize=9)

    plt.xlim(-0.5, GRID_SIZE - 0.5)
    plt.ylim(-0.5, GRID_SIZE - 0.5)
    plt.xticks(range(0, GRID_SIZE, 1))
    plt.yticks(range(0, GRID_SIZE, 1))
    plt.grid(True)

    if day_number is not None:
        plt.title(f"Police Allocation Grid - Day {day_number}")
    else:
        plt.title("Police Allocation Grid")

    plt.scatter([], [], color="blue", label="Police")
    plt.scatter([], [], color="red", label="Crime Severity 1")
    plt.scatter([], [], color="orange", label="Crime Severity 2")
    plt.scatter([], [], color="green", label="Crime Severity 3")
    plt.plot([], [], linestyle="--", linewidth=1, label="Assignment")
    plt.legend()

    plt.tight_layout()
    plt.show()

# 30 day simulation
def run_simulation(days=30, show_each_day=False):
    all_daily_stats = []
    daily_records = []

    for day in range(1, days + 1):
        police, crimes = generate_day()
        assignments = strategy_optimised(police, crimes)
        day_stats = calculate_day_stats(police, crimes, assignments)

        all_daily_stats.append(day_stats)

        daily_records.append({
            "day": day,
            "police": police,
            "crimes": crimes,
            "assignments": assignments,
            "stats": day_stats
        })

        if show_each_day:
            severity_counts = Counter(c["severity"] for c in crimes)

            print(f"\n--- Day {day} ---")
            print(f"Police: {day_stats['num_police']}")
            print(f"Crimes: {day_stats['num_crimes']}")
            print(
                f"Severity 1: {severity_counts[1]} | "
                f"Severity 2: {severity_counts[2]} | "
                f"Severity 3: {severity_counts[3]}"
            )
            print(f"Assigned: {day_stats['num_assigned']}")
            print(f"Missed: {day_stats['num_missed']}")
            print(
                f"Missed by severity -> "
                f"1: {day_stats['missed_severity_1']} | "
                f"2: {day_stats['missed_severity_2']} | "
                f"3: {day_stats['missed_severity_3']}"
            )

    total_police = sum(d["num_police"] for d in all_daily_stats)
    total_crimes = sum(d["num_crimes"] for d in all_daily_stats)
    total_assigned = sum(d["num_assigned"] for d in all_daily_stats)
    total_missed = sum(d["num_missed"] for d in all_daily_stats)

    total_missed_s1 = sum(d["missed_severity_1"] for d in all_daily_stats)
    total_missed_s2 = sum(d["missed_severity_2"] for d in all_daily_stats)
    total_missed_s3 = sum(d["missed_severity_3"] for d in all_daily_stats)

    total_assigned_s1 = sum(d["assigned_severity_1"] for d in all_daily_stats)
    total_assigned_s2 = sum(d["assigned_severity_2"] for d in all_daily_stats)
    total_assigned_s3 = sum(d["assigned_severity_3"] for d in all_daily_stats)

    print("\n==============================")
    print(f"SIMULATION SUMMARY: {days} DAYS")
    print("==============================")
    print(f"Total police available: {total_police}")
    print(f"Total crimes generated: {total_crimes}")
    print(f"Total crimes assigned: {total_assigned}")
    print(f"Total crimes missed: {total_missed}")
    print()
    print("Assigned crimes by severity:")
    print(f"Severity 1: {total_assigned_s1}")
    print(f"Severity 2: {total_assigned_s2}")
    print(f"Severity 3: {total_assigned_s3}")
    print()
    print("Missed crimes by severity:")
    print(f"Severity 1: {total_missed_s1}")
    print(f"Severity 2: {total_missed_s2}")
    print(f"Severity 3: {total_missed_s3}")
    print()
    print("Average per day:")
    print(f"Police: {total_police / days:.2f}")
    print(f"Crimes: {total_crimes / days:.2f}")
    print(f"Assigned: {total_assigned / days:.2f}")
    print(f"Missed: {total_missed / days:.2f}")

    return all_daily_stats, daily_records


# Visualise each day individually
def view_days_loop(daily_records):
    total_days = len(daily_records)

    while True:
        user_input = input(
            f"\nWhich day would you like to see? Enter 1-{total_days}, or 'q' to quit: "
        ).strip().lower()

        if user_input == "q":
            print("Exiting day viewer.")
            break

        if not user_input.isdigit():
            print("Invalid input. Please enter a number or 'q'.")
            continue

        day_number = int(user_input)

        if not (1 <= day_number <= total_days):
            print(f"Please enter a number between 1 and {total_days}.")
            continue

        chosen_day = daily_records[day_number - 1]

        print(f"\n--- Viewing Day {day_number} ---")
        print(f"Police: {chosen_day['stats']['num_police']}")
        print(f"Crimes: {chosen_day['stats']['num_crimes']}")
        print(f"Assigned: {chosen_day['stats']['num_assigned']}")
        print(f"Missed: {chosen_day['stats']['num_missed']}")

        plot_grid(
            chosen_day["police"],
            chosen_day["crimes"],
            chosen_day["assignments"],
            day_number=day_number
        )

# Run block
if __name__ == "__main__":
    all_stats, daily_records = run_simulation(days=30, show_each_day=False)
    view_days_loop(daily_records)
