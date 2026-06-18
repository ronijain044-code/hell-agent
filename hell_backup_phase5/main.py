from planner import create_plan
from reporter import print_report
from executor import run_command

from command_router import (
    route_command
)


def main():

    while True:

        task = input("Hell > ")

        if task.lower() in [
            "exit",
            "quit"
        ]:
            break

        command_result = route_command(
            task
        )

        if command_result:

            print()
            print(command_result)
            print()

            continue

        plan = create_plan(task)

        print_report(plan)

        if plan.get("command"):

            print(
                "\n=== EXECUTION ===\n"
            )

            result = run_command(
                plan["command"]
            )

            print(
                result["stdout"]
            )

            if result["stderr"]:

                print(
                    result["stderr"]
                )


if __name__ == "__main__":

    main()
