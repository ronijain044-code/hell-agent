from capability_graph import (
    tools_for_capability
)

from tool_scoring import (
    score
)


INTENT_CAPABILITIES = {

    "subdomain_enum": [
        "subdomain_discovery"
    ],

    "web_enum": [
        "http_probe",
        "endpoint_discovery"
    ],

    "smb_enum": [
        "smb_enum"
    ],

    "active_directory": [
        "directory_mapping"
    ]
}


def build_capability_workflow(
    category
):

    capabilities = INTENT_CAPABILITIES.get(
        category,
        []
    )

    workflow = []

    for capability in capabilities:

        candidates = tools_for_capability(
            capability
        )

        ranked = sorted(
            candidates,
            key=lambda x: score(x),
            reverse=True
        )

        workflow.extend(
            ranked
        )

    return list(
        dict.fromkeys(workflow)
    )
