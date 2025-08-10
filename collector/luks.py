import subprocess
import re

def collect_luks_info(hostname):
    try:
        lsblk_out = subprocess.check_output(
            ['lsblk', '-rn', '-o', 'NAME,MOUNTPOINT,TYPE'],
            text=True
        )
        luks = []
        for line in lsblk_out.splitlines():
            fields = line.strip().split(None, 2)
            if len(fields) < 3:
                continue
            name, mount, typ = fields
            device = f"/dev/{name}" if not name.startswith("mapper/") else f"/dev/mapper/{name.split('/',1)[1]}"
            encrypted = False
            method = "none"
            status = ""
            if typ == "crypt":
                encrypted = True
                try:
                    cs = subprocess.check_output(
                        ['cryptsetup', 'status', device],
                        text=True,
                        stderr=subprocess.STDOUT
                    )
                    if "is inactive" in cs:
                        status = "inactive"
                        method = "unknown"
                    else:
                        match = re.search(r'type:\s*(\w+)', cs)
                        if match:
                            m = match.group(1)
                            if m.startswith("LUKS"):
                                method = "LUKS"
                            else:
                                method = m
                        else:
                            method = "dm-crypt"
                        status = "active" if "is active" in cs else "unknown"
                except Exception:
                    status = "unknown"
                    method = "unknown"
            luks.append({
                "hostname": hostname,
                "device": device,
                "mountpoint": mount,
                "encrypted": encrypted,
                "encryption_method": method,
                "status": status
            })
        return luks
    except Exception as e:
        return [{"hostname": hostname, "error": str(e)}]
