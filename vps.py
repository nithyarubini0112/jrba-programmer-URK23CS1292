
import argparse
import csv
import json
import sys
from pathlib import Path

from models import Hub, make_parcel
from algorithms import build_graph, shortest_route


def load_bookings(path):
    """Load valid bookings and collect rejected CSV rows."""

    hub = Hub("Tiruchirappalli")
    rejected = []
    seen_ids = set()

    with open(path, "r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)

        for row in reader:
            line_number = reader.line_num

            if not row or all(not value.strip() for value in row):
                continue

            # Skip the header
            if line_number == 1:
                continue

            row = [value.strip() for value in row]

            if len(row) != 5:
                rejected.append({
                    "line": line_number,
                    "reason": "Expected exactly 5 values"
                })
                continue

            parcel_id, sender, destination, weight_text, service = row

            try:
                if not weight_text:
                    raise ValueError("Weight is required")

                try:
                    weight = float(weight_text)
                except ValueError:
                    raise ValueError("Weight must be a number")

                parcel = make_parcel(
                    parcel_id,
                    sender,
                    destination,
                    weight,
                    service
                )

                hub.add(parcel)

            except ValueError as error:
                rejected.append({
                    "line": line_number,
                    "reason": str(error)
                })

    return hub, rejected


def summary_command(path):
    """Display booking summary."""

    hub, rejected = load_bookings(path)

    service_counts = {
        "express": 0,
        "fragile": 0,
        "standard": 0
    }

    for parcel in hub:
        service_counts[parcel.service] += 1

    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(
        "By service: "
        + ", ".join(
            f"{service}={count}"
            for service, count in sorted(service_counts.items())
        )
    )


def export_command(path, output):
    """Export booking information to JSON."""

    hub, rejected = load_bookings(path)

    parcels = [parcel.to_dict() for parcel in hub]

    report = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": parcels
    }

    output_path = Path(output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"Wrote {output} ({len(hub)} parcels)")




def route_command(start, end, roads_path):
    """Find the shortest route between two towns."""

    roads = []

    with open(roads_path, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.reader(file)

        # Skip blank lines before the header
        header = next(
            (row for row in reader if row and any(x.strip() for x in row)),
            None
        )

        if header is None or len(header) < 3:
            raise ValueError("Invalid roads CSV header")

        for row in reader:
            if not row or all(not value.strip() for value in row):
                continue

            if len(row) < 3:
                continue

            town_a = row[0].strip()
            town_b = row[1].strip()
            distance = float(row[2].strip())

            roads.append((town_a, town_b, distance))

    graph = build_graph(roads)

    distance, route = shortest_route(graph, start, end)

    if distance is None:
        print(f"No route from {start} to {end}")
    else:
        print(f"{' -> '.join(route)} ({distance:g} km)")

def main(argv=None):
    """Command-line application entry point."""

    parser = argparse.ArgumentParser(
        description="Vaigai Parcel Service"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("bookings")

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("bookings")
    export_parser.add_argument("output")

    route_parser = subparsers.add_parser("route")
    route_parser.add_argument("start")
    route_parser.add_argument("end")
    route_parser.add_argument(
        "--roads",
        default="data/roads.csv"
    )

    args = parser.parse_args(argv)

    try:
        if args.command == "summary":
            summary_command(args.bookings)

        elif args.command == "export":
            export_command(args.bookings, args.output)

        elif args.command == "route":
            route_command(args.start, args.end, args.roads)

        return 0

    except FileNotFoundError as error:
        print(f"Error: file not found: {error.filename}", file=sys.stderr)
        return 1

    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
