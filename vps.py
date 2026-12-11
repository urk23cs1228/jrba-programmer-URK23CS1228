
import csv
import json
import argparse
import sys
from pathlib import Path

from models import Hub, make_parcel
from algorithms import build_graph, shortest_route


def load_bookings(path):
    """Load valid bookings and collect rejected rows."""

    hub = Hub("Tiruchirappalli")
    rejected = []

    try:
        with open(path, "r", newline="", encoding="utf-8") as file:
            reader = csv.reader(file)

            # Skip the header
            next(reader, None)

            for row in reader:
                line_number = reader.line_num

                # Skip empty lines without rejecting them
                if not row:
                    continue

                # Remove spaces around every value
                row = [value.strip() for value in row]

                # Check number of columns
                if len(row) != 5:
                    rejected.append({
                        "line": line_number,
                        "reason": "Expected 5 values"
                    })
                    continue

                parcel_id, sender, destination, weight, service = row

                # Check numeric weight
                try:
                    weight_kg = float(weight)
                except ValueError:
                    rejected.append({
                        "line": line_number,
                        "reason": "Weight must be a number"
                    })
                    continue

                # Create and add parcel
                try:
                    parcel = make_parcel(
                        parcel_id,
                        sender,
                        destination,
                        weight_kg,
                        service
                    )

                    hub.add(parcel)

                except ValueError as error:
                    rejected.append({
                        "line": line_number,
                        "reason": str(error)
                    })

    except FileNotFoundError:
        raise

    return hub, rejected


def summary_command(args):
    """Display booking summary."""

    hub, rejected = load_bookings(args.bookings)

    parcels = list(hub)

    valid_count = len(parcels)
    rejected_count = len(rejected)

    total_charge = sum(parcel.charge() for parcel in parcels)

    service_counts = {
        "express": 0,
        "fragile": 0,
        "standard": 0
    }

    for parcel in parcels:
        service_counts[parcel.service] += 1

    print(f"Valid bookings: {valid_count}")
    print(f"Rejected rows: {rejected_count}")
    print(f"Total charge: Rs {total_charge}")
    print(
        "By service: "
        + ", ".join(
            f"{service}={count}"
            for service, count in sorted(service_counts.items())
        )
    )

    return 0


def export_command(args):
    """Export valid bookings and rejected rows into JSON."""

    hub, rejected = load_bookings(args.bookings)

    parcels = list(hub)

    total_charge = sum(parcel.charge() for parcel in parcels)

    output_path = Path(args.output)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    report = {
        "valid_count": len(parcels),
        "rejected": rejected,
        "total_charge": total_charge,
        "parcels": [parcel.to_dict() for parcel in parcels]
    }

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print(f"Wrote {output_path} ({len(parcels)} parcels)")

    return 0



def route_command(args):
    """Find the shortest route between two towns."""

    roads_path = args.roads

    if roads_path is None:
        roads_path = Path(__file__).parent / "data" / "roads.csv"

    rows = []

    with open(roads_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)

        for row in reader:

            # Skip empty lines
            if not row or not any(value.strip() for value in row):
                continue

            # Skip the CSV header
            if row[-1].strip().lower() in ("km", "distance", "distance_km"):
                continue

            if len(row) != 3:
                raise ValueError(f"Invalid road row: {row}")

            town_a = row[0].strip()
            town_b = row[1].strip()

            try:
                km = float(row[2].strip())
            except ValueError:
                raise ValueError(f"Invalid road distance: {row[2]}")

            rows.append((town_a, town_b, km))

    graph = build_graph(rows)

    distance, path = shortest_route(
        graph,
        args.start,
        args.end
    )

    if distance is None:
        print(f"No route from {args.start} to {args.end}")
    else:
        print(" -> ".join(path) + f" ({distance} km)")

    return 0


def main(argv=None):
    """Parse arguments and execute the requested command."""

    parser = argparse.ArgumentParser(
        description="Vaigai Parcel Service CLI"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Summary command
    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("bookings")
    summary_parser.set_defaults(func=summary_command)

    # Export command
    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("bookings")
    export_parser.add_argument("output")
    export_parser.set_defaults(func=export_command)

    # Route command
    route_parser = subparsers.add_parser("route")
    route_parser.add_argument("start")
    route_parser.add_argument("end")
    route_parser.add_argument("--roads")
    route_parser.set_defaults(func=route_command)

    args = parser.parse_args(argv)

    try:
        return args.func(args)

    except FileNotFoundError as error:
        print(
            f"Error: file not found: {error.filename}",
            file=sys.stderr
        )
        return 1

    except ValueError as error:
        message = str(error)

        if message.startswith("Unknown town:"):
            print(f"Error: {message}", file=sys.stderr)
        else:
            print(f"Error: {message}", file=sys.stderr)

        return 1


if __name__ == "__main__":
    sys.exit(main())
