from planner import create_plan
from reporter import print_report
from executor import run_command


def main():

    task = input("Hell > ")

    plan = create_plan(task)

    print_report(plan)

    if plan["command"]:

        print("\n=== EXECUTION ===\n")

        result = run_command(plan["command"])

        print(result["stdout"])

        if result["stderr"]:

            print(result["stderr"])


if __name__ == "__main__":
    main()
