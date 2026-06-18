def recommend_next_steps(observations):

    recommendations = []

    for item in observations:

        item = item.lower()

        if "http" in item:

            recommendations.extend([

                "httpx",

                "ffuf",

                "nuclei"
            ])

        if "https" in item:

            recommendations.extend([

                "httpx",

                "nuclei"
            ])

        if "smb" in item:

            recommendations.extend([

                "netexec",

                "enum4linux",

                "smbclient"
            ])

        if "ldap" in item:

            recommendations.extend([

                "ldapsearch",

                "bloodhound"
            ])

        if "ssh" in item:

            recommendations.extend([

                "ssh-audit"
            ])

    return list(
        dict.fromkeys(
            recommendations
        )
    )
