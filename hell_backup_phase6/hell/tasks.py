def task_to_command(task):

    task = task.lower()

    if task == "show ip":

        return "ip a"

    if task == "show ports":

        return "ss -tulpn"

    if task == "show processes":

        return "ps aux"

    if task == "show disks":

        return "df -h"

    return None
