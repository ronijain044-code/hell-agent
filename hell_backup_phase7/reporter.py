def print_report(plan):

    print("\n=== HELL PLAN ===\n")

    print("Task:")
    print(plan["task"])

    print("\nSteps:")

    for i, step in enumerate(
        plan["steps"],
        start=1
    ):

        print(
            f"{i}. {step}"
        )

    print("\n=== TOOL STATUS ===\n")

    for tool, status in plan["installed"].items():

        if status:

            print(
                f"[INSTALLED] {tool}"
            )

        else:

            print(
                f"[MISSING] {tool}"
            )

    print("\n=== INSTALL PLAN ===\n")

    if len(plan["install_plan"]) == 0:

        print(
            "Nothing to install"
        )

    else:

        for item in plan["install_plan"]:

            print(
                f"[INSTALL] {item['tool']}"
            )

            print(
                item["command"]
            )

            print()

    print("\n=== WORKFLOW ===\n")

    for step in plan["workflow"]:

        print(
            f"- {step}"
        )

    print("\n=== COMMANDS ===\n")

    for cmd in plan["commands"]:

        print(cmd)

    print("\n=== DISCOVERED TOOLS ===\n")

    for tool in plan["tools"][:10]:

        print(tool)
