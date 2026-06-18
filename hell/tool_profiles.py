TOOLS = {
    "nmap": {
        "category": "recon",
        "priority": 10,
        "install_type": "apt",
        "verify": "nmap --version",
        "install": ["sudo apt update", "sudo apt install -y nmap"],
        "modes": {
            "service_scan": "nmap -sV -Pn -T4 {target}",
            "full_scan": "nmap -sV -Pn -p- --min-rate 5000 {target}",
            "quick": "nmap -F -Pn {target}",
            "vuln_scan": "nmap -sV -Pn --script vuln -T4 {target}",
            "smb_scan": "nmap -p 445,139 --script smb-enum-shares,smb-vuln-ms17-010 -Pn {target}",
            "os_detect": "nmap -O -Pn {target}"
        }
    },
    "subfinder": {
        "category": "subdomain_enum",
        "priority": 10,
        "install_type": "go",
        "verify": "subfinder -version",
        "install": ["go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest"],
        "modes": {
            "basic": "subfinder -d {target} -silent",
            "verbose": "subfinder -d {target}"
        }
    },
    "assetfinder": {
        "category": "subdomain_enum",
        "priority": 9,
        "install_type": "go",
        "verify": "assetfinder --help",
        "install": ["go install github.com/tomnomnom/assetfinder@latest"],
        "modes": {
            "basic": "assetfinder --subs-only {target}"
        }
    },
    "amass": {
        "category": "subdomain_enum",
        "priority": 10,
        "install_type": "apt",
        "verify": "amass --version",
        "install": ["sudo apt install amass -y"],
        "modes": {
            "enum": "amass enum -passive -d {target}"
        }
    },
    "httpx": {
        "category": "web_enum",
        "priority": 10,
        "install_type": "go",
        "verify": "httpx -version",
        "install": ["go install github.com/projectdiscovery/httpx/cmd/httpx@latest"],
        "modes": {
            "probe": "httpx {target}",
            "probe_list": "httpx -l {target}"
        }
    },
    "katana": {
        "category": "web_enum",
        "priority": 10,
        "install_type": "go",
        "verify": "katana -version",
        "install": ["go install github.com/projectdiscovery/katana/cmd/katana@latest"],
        "modes": {
            "crawl": "katana -u {target} -silent -jc -d 3",
            "deep": "katana -u {target} -d 5 -jc"
        }
    },
    "nuclei": {
        "category": "vuln_scan",
        "priority": 10,
        "install_type": "go",
        "verify": "nuclei -version",
        "install": ["go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest"],
        "modes": {
            "default": "nuclei -u {target} -silent",
            "severity_high": "nuclei -u {target} -severity high,critical -silent",
            "tech": "nuclei -u {target} -tags tech -silent"
        }
    },
    "ffuf": {
        "category": "web_enum",
        "priority": 9,
        "install_type": "apt",
        "verify": "ffuf -V",
        "install": ["sudo apt install ffuf -y"],
        "modes": {
            "dir_fuzz": "ffuf -u {target}/FUZZ -w /usr/share/wordlists/dirb/common.txt -mc 200,301,302,403 -silent"
        }
    },
    "gobuster": {
        "category": "web_enum",
        "priority": 8,
        "install_type": "apt",
        "verify": "gobuster --help",
        "install": ["sudo apt install gobuster -y"],
        "modes": {
            "dir": "gobuster dir -u {target} -w /usr/share/wordlists/dirb/common.txt -q"
        }
    },
    "netexec": {
        "category": "smb_enum",
        "priority": 10,
        "install_type": "apt",
        "verify": "netexec --version",
        "install": ["sudo apt install netexec -y"],
        "modes": {
            "smb": "netexec smb {target}",
            "smb_shares": "netexec smb {target} --shares",
            "ldap": "netexec ldap {target}"
        }
    },
    "enum4linux": {
        "category": "smb_enum",
        "priority": 9,
        "install_type": "apt",
        "verify": "enum4linux --help",
        "install": ["sudo apt install enum4linux -y"],
        "modes": {
            "default": "enum4linux -a {target}"
        }
    },
    "smbclient": {
        "category": "smb_enum",
        "priority": 8,
        "install_type": "apt",
        "verify": "smbclient --version",
        "install": ["sudo apt install smbclient -y"],
        "modes": {
            "shares": "smbclient -L //{target} -N -t 10"
        }
    },
    "whatweb": {
        "category": "web_enum",
        "priority": 8,
        "install_type": "apt",
        "verify": "whatweb --version",
        "install": ["sudo apt install whatweb -y"],
        "modes": {
            "default": "whatweb {target} -a 3"
        }
    },
    "nikto": {
        "category": "web_enum",
        "priority": 7,
        "install_type": "apt",
        "verify": "nikto --version",
        "install": ["sudo apt install nikto -y"],
        "modes": {
            "default": "nikto -h {target} -nointeractive"
        }
    },
    "bloodhound": {
        "category": "active_directory",
        "priority": 10,
        "install_type": "apt",
        "verify": "bloodhound-python --help",
        "install": ["sudo apt install bloodhound -y"],
        "modes": {}
    },
    "ldapsearch": {
        "category": "active_directory",
        "priority": 8,
        "install_type": "apt",
        "verify": "ldapsearch --help",
        "install": ["sudo apt install ldap-utils -y"],
        "modes": {
            "basic": "ldapsearch -x -H ldap://{target} -b ''"
        }
    },
    "ssh-audit": {
        "category": "ssh_audit",
        "priority": 9,
        "install_type": "pip",
        "verify": "ssh-audit --help",
        "install": ["pip install ssh-audit"],
        "modes": {
            "default": "ssh-audit {target}"
        }
    },
    "sqlmap": {
        "category": "web_vuln",
        "priority": 8,
        "install_type": "apt",
        "verify": "sqlmap --version",
        "install": ["sudo apt install sqlmap -y"],
        "modes": {
            "default": "sqlmap -u {target} --batch --level=2"
        }
    },
    "wafw00f": {
        "category": "web_enum",
        "priority": 7,
        "install_type": "pip",
        "verify": "wafw00f --version",
        "install": ["pip install wafw00f"],
        "modes": {
            "default": "wafw00f {target}"
        }
    }
}
