from planner import create_plan

from reporter import print_report

from executor_v2 import run_command

from workflow_runner import run_workflow

from reasoning_engine import analyze_results

from result_store import save_results

from report_generator import generate_report

from command_router import route_command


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

        if plan["command"]:

            print(
                "\n=== EXECUTION ===\n"
            )

            result = run_command(
                plan["command"]
            )

            print(
                result["stdout"]
            )

            continue

        if len(plan["commands"]) == 0:

            continue

        print(
            "\n=== READY TO EXECUTE ===\n"
        )

        answer = input(
            "Run workflow? [Y/n]: "
        )

        if answer.lower() == "n":

            continue

        workflow_result = run_workflow(

            plan["commands"]
        )

        observations = analyze_results(

            workflow_result
        )

        report = generate_report(

            task,

            workflow_result
        )

        saved_file = save_results(

            task,

            workflow_result
        )

        print(report)

        print(
            "\n=== OBSERVATIONS ===\n"
        )

        if observations:

            for item in observations:

                print(
                    f"- {item}"
                )

        else:

            print(
                "No observations"
            )

        print(
            "\n=== SAVED ===\n"
        )

        print(saved_file)


if __name__ == "__main__":

    main()
