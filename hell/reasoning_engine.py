def analyze_results(workflow_data):

    observations = []

    for result in workflow_data["results"]:

        text = (
            result["stdout"] +
            result["stderr"]
        ).lower()

        command = result["command"].lower()

        #
        # Port Based
        #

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

        #
        # Tool Based
        #

        if "netexec smb" in command:

            if result["success"]:

                observations.append(
                    "SMB enumeration attempted"
                )

        if "enum4linux" in command:

            observations.append(
                "Enum4linux executed"
            )

        if "smbclient" in command:

            observations.append(
                "SMB share enumeration attempted"
            )

        if "subfinder" in command:

            observations.append(
                "Subdomain enumeration performed"
            )

        if "httpx" in command:

            observations.append(
                "HTTP probing performed"
            )

        if "nuclei" in command:

            observations.append(
                "Vulnerability scan performed"
            )

        #
        # Error Analysis
        #

        if "connection refused" in text:

            observations.append(
                "Connection refused"
            )

        if "timed out" in text:

            observations.append(
                "Target timeout"
            )

        if "host seems down" in text:

            observations.append(
                "Host appears offline"
            )

        if "access denied" in text:

            observations.append(
                "Access denied"
            )

        if "authentication failed" in text:

            observations.append(
                "Authentication failed"
            )

    return list(
        dict.fromkeys(
            observations
        )
    )
