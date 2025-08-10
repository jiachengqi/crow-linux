# crow-linux


LUKS/dm-crypt encryption status for each block device

crow-linux collects LUKS/dm-crypt volume encryption status on a Linux host using `lsblk` and `cryptsetup`.

## Features

* Discovers block devices and mountpoints via `lsblk`.
* Queries encryption status using `cryptsetup`.
* Outputs findings in JSON format.

## Prerequisites

* Python 3.6 or higher
* `cryptsetup` installed and available in PATH
* Linux host with `lsblk`


## Usage

Run the main script and collect output in the `output/` directory as `luks.json`:

```bash
python3 main.py
```

By default, `main.py` will:

1. Discover all block devices and their mountpoints using `lsblk`.
2. Check each device for LUKS/dm-crypt encryption via `cryptsetup`.
3. Write a JSON report to `output/luks.json`.

### Docker Example

You can run `crow-linux` inside a privileged Docker container for testing:

```bash
docker run -it --rm --name test-crow --privileged ubuntu:24.04 /bin/bash

# Inside the container:
apt update && apt install -y python3 cryptsetup
# Mount or clone the crow-linux project into the container
cd /path/to/crow-linux
python3 main.py
```

The report will be saved at `output/luks.json` in the project directory.

## Example Output

```json
[
  {
    "hostname": "21452ef149cc",
    "device": "/dev/vda1",
    "mountpoint": "/etc/hosts",
    "encrypted": false,
    "encryption_method": "none",
    "status": ""
  }
]
```

After creating and mounting a LUKS volume, `main.py` will detect it:

```json
[
  {
    "hostname": "21452ef149cc",
    "device": "/dev/mycrypt",
    "mountpoint": "/mnt/crypt",
    "encrypted": true,
    "encryption_method": "unknown",
    "status": "unknown"
  },
  {
    "hostname": "21452ef149cc",
    "device": "/dev/vda1",
    "mountpoint": "/etc/hosts",
    "encrypted": false,
    "encryption_method": "none",
    "status": ""
  }
]
```

## Testing with a LUKS Volume

To create a temporary LUKS container on a regular VM:

```bash
fallocate -l 100M /tmp/cryptcontainer
cryptsetup luksFormat /tmp/cryptcontainer
cryptsetup open /tmp/cryptcontainer mycrypt
mkfs.ext4 /dev/mapper/mycrypt
mkdir /mnt/crypt
mount /dev/mapper/mycrypt /mnt/crypt
```

Re-run the script:

```bash
python3 main.py
```

You should see `/dev/mapper/mycrypt` reported as encrypted.

## Output Structure

Each JSON object in the array has the following fields:

* `hostname`: the system hostname.
* `device`: the block device path.
* `mountpoint`: the mountpoint for the device.
* `encrypted`: boolean indicating LUKS/dm-crypt encryption.
* `encryption_method`: reported method or "none".
* `status`: any additional status information.
