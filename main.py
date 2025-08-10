import os
import json
from collector.luks import collect_luks_info


def ensure_output():
    if not os.path.exists('output'):
        os.mkdir('output')

def main():
    hostname = os.environ.get('CROW_HOSTNAME', os.uname().nodename)
    luks_data = collect_luks_info(hostname)
    with open('output/luks.json', 'w') as f:
        json.dump(luks_data, f, indent=2)

if __name__ == "__main__":
    ensure_output()
    main()
