from database import ColonizationDatabase


def calculate_remaining(colony):

    total_remaining = 0
    unfinished_resources = 0

    for resource in colony["resources"].values():

        remaining = (
            resource["required"]
            - resource["provided"]
        )

        if remaining > 0:

            unfinished_resources += 1
            total_remaining += remaining

    return (
        total_remaining,
        unfinished_resources
    )


def main():

    db = ColonizationDatabase()

    print()
    print("=" * 100)
    print("COLONIZATION DEBUG")
    print("=" * 100)

    colonies = list(
        db.data["colonies"].values()
    )

    colonies.sort(
        key=lambda c: c.get(
            "last_update",
            ""
        )
    )

    for colony in colonies:

        remaining, resources = (
            calculate_remaining(colony)
        )

        print()
        print("-" * 100)

        print(
            f"NAME       : "
            f"{colony.get('name', 'UNKNOWN')}"
        )

        print(
            f"MARKET ID  : "
            f"{colony['market_id']}"
        )

        print(
            f"SYSTEM     : "
            f"{colony.get('system', 'UNKNOWN')}"
        )

        print(
            f"PROGRESS   : "
            f"{colony['progress'] * 100:.3f}%"
        )

        print(
            f"COMPLETE   : "
            f"{colony['complete']}"
        )

        print(
            f"FAILED     : "
            f"{colony['failed']}"
        )

        print(
            f"LAST UPDATE: "
            f"{colony['last_update']}"
        )

        print(
            f"OPEN ITEMS : "
            f"{resources}"
        )

        print(
            f"REMAINING  : "
            f"{remaining:,} t"
        )

    print()
    print("-" * 100)
    print(
        f"Total colonies: "
        f"{len(colonies)}"
    )


if __name__ == "__main__":
    main()