from planner import create_plan
from reporter import print_report
from executor_v2 import run_command
from workflow_runner import run_workflow
from reasoning_engine import analyze_results
from result_store import save_results
from report_generator import generate_report
from command_router import route_command
from memory_engine import add_history, add_finding, add_recommendation
from decision_engine import recommend_next_steps


def main():

    print("\n=== HELL AGENT ONLINE ===\n")
    print("Commands: history | findings | recommendations | list repos | update knowledge | exit\n")

    while True:

        try:
            task = input("Hell > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n[EXIT]")
            break

        if not task:
            continue

        if task.lower() in ["exit", "quit"]:
            break

        command_result = route_command(task)

        if command_result is not None:
            print()
            print(command_result)
            print()
            continue

        plan = create_plan(task)

        print_report(plan)

        # Handle direct system commands (show ip, show ports etc)
        if plan["command"] is not None:
            print("\n=== EXECUTION ===\n")
            result = run_command(plan["command"])
            print(result["stdout"])
            if result["stderr"]:
                print(result["stderr"])
            continue

        # Handle workflow
        if len(plan["commands"]) == 0:
            print("\n[!] No commands could be built. Check if target was detected and tools are installed.\n")
            continue

        if plan.get("missing"):
            print(f"\n[!] Missing tools (not installed): {', '.join(plan['missing'])}\n")

        print("\n=== READY TO EXECUTE ===\n")

        answer = input("Run workflow? [Y/n]: ").strip().lower()

        if answer == "n":
            continue

        workflow_result = run_workflow(plan["commands"])

        observations = analyze_results(workflow_result)

        add_history(task)

        for item in observations:
            add_finding(item)

        recommendations = recommend_next_steps(observations)

        for item in recommendations:
            add_recommendation(item)

        report = generate_report(task, workflow_result)

        saved_file = save_results(task, workflow_result)

        print(report)

        print("\n=== OBSERVATIONS ===\n")

        if observations:
            for item in observations:
                print(f"  - {item}")
        else:
            print("  None")

        print("\n=== RECOMMENDED NEXT TOOLS ===\n")

        if recommendations:
            for item in recommendations:
                print(f"  - {item}")
        else:
            print("  None")

        print(f"\n=== SAVED: {saved_file} ===\n")


if __name__ == "__main__":
    main()
