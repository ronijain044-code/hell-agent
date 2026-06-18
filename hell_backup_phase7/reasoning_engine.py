def analyze_results(workflow_data):

    observations = []

    for result in workflow_data["results"]:

        text = (
            result["stdout"] +
            result["stderr"]
        ).lower()

        if "80/tcp" in text:

            observations.append(
                "HTTP service observed"
            )

        if "443/tcp" in text:

            observations.append(
                "HTTPS service observed"
            )

        if "445/tcp" in text:

            observations.append(
                "SMB service observed"
            )

        if "389/tcp" in text:

            observations.append(
                "LDAP service observed"
            )

        if "22/tcp" in text:

            observations.append(
                "SSH service observed"
            )

    return list(
        dict.fromkeys(
            observations
        )
    )
