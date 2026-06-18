TOOLS = {

    "nmap": {

        "category": "recon",

        "priority": 10,

        "install_type": "apt",

        "verify": "nmap --version",

        "install": [
            "sudo apt update",
            "sudo apt install -y nmap"
        ],

        "modes": {

            "service_scan":
                "nmap -sV {target}",

            "aggressive":
                "nmap -A {target}",

            "full_ports":
                "nmap -p- {target}",

            "vuln":
                "nmap --script vuln {target}"
        }
    },

    "subfinder": {

        "category": "recon",

        "priority": 10,

        "install_type": "go",

        "verify": "subfinder -version",

        "install": [

            "go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest"
        ],

        "modes": {

            "basic":
                "subfinder -d {target}",

            "silent":
                "subfinder -silent -d {target}"
        }
    },

    "httpx": {

        "category": "recon",

        "priority": 10,

        "install_type": "go",

        "verify": "httpx -version",

        "install": [

            "go install github.com/projectdiscovery/httpx/cmd/httpx@latest"
        ],

        "modes": {

            "probe":
                "httpx -l {target}"
        }
    },

    "nuclei": {

        "category": "vuln_scan",

        "priority": 10,

        "install_type": "go",

        "verify": "nuclei -version",

        "install": [

            "go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest"
        ],

        "modes": {

            "default":
                "nuclei -u {target}"
        }
    }
}
