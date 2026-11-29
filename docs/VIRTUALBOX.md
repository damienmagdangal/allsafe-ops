# Allsafe Ops VirtualBox template and clone guide

Use this procedure for the Ubuntu 24.04 full-OS exercises. Preparation is manual. The worker requires one dedicated, powered-off template, its registration UUID, a private password file and a separate clone directory. A template stays offline after enrollment. Each exercise gets a new clone. The Docker exercises have a separate startup path in the [deployment manual](DEPLOYMENT.md).

The team checked these commands against the VirtualBox 7.2 command reference on 28 November 2026. Use a host with hardware virtualization for live validation. Check Windows 11 and VirtualBox on Ubuntu. Check Guest Additions, snapshot recovery, and the interactive VM terminal. Record the host architecture and versions when completing the final checklist. [Oracle VBoxManage reference](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/vboxmanage.html)

## 1. Prepare the host

1. Use a machine on which you can create training VMs. On an x86-64 host, enable its supported hardware virtualization in firmware if needed. Install the current maintenance build of VirtualBox 7.2 for that host. The base edition supplies the features used here. For a Windows driver conflict or an Ubuntu Secure Boot signature problem, follow the host vendor's supported driver installation steps. Keep existing security protections enabled. [Oracle installation](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/installation.html)
2. Create a dedicated, unprivileged OS account for the provider. Start VirtualBox Manager as that account. Keep its VM registry, clone directory and credential file private. A machine registered to another user's VirtualBox installation can be invisible to this account.
3. Plan 1 vCPU and 1,536 MiB for each current catalog VM. Allow more RAM during OS installation, for example 3 GiB. Use a 24 GiB dynamically allocated virtual disk for the template. The catalog's 8 GiB figure is a guest requirement. Actual clone size comes from the template. Reserve space for the template, a full clone and snapshot growth, plus space for a clean restore. A conservative starting budget is 75 GiB free on the host. Check free space before starting another exercise. Disk snapshots grow as the guest writes.
4. Run the native provider worker on the host where VBoxManage and the VM registry are installed. Use the web service startup and shared application-data configuration in the deployment manual. A Docker Desktop Linux container cannot manage the Windows registry with its own VBoxManage. Keep the native worker account's virtualization and credential access separate from the web process.

On Ubuntu, run this command in Bash from any directory.

```bash
VBoxManage --version
```

On Windows, run this command in PowerShell from any directory. If you chose a custom installation directory, replace the path.

```powershell
$VBox = Join-Path $env:ProgramFiles 'Oracle\VirtualBox\VBoxManage.exe'
& $VBox --version
```

The expected output identifies the installed version and revision. Keep it with the acceptance record.

## 2. Authenticate the installer

1. Open Canonical's Ubuntu 24.04 LTS release directory. Download its current **live-server** ISO for the host architecture, `SHA256SUMS` and `SHA256SUMS.gpg` into a private empty working directory. This guide targets the amd64 ISO. VirtualBox ARM hosts require separate validation. [Ubuntu 24.04 release files](https://releases.ubuntu.com/24.04/)
2. Use Canonical's verification instructions to authenticate the image-signing public key. Compare the **full fingerprint** against their published value. Import the authenticated key into GnuPG or use a trusted Ubuntu archive keyring that contains it. Verify the detached signature before accepting a checksum. Keep the ISO filename, verified digest, signer fingerprint and download date. [Canonical image verification](https://ubuntu.com/tutorials/how-to-verify-ubuntu)
3. In Bash in the download directory, run the commands below. `gpg` must identify the expected signing key. The downloaded ISO must have an `OK` result.

```bash
gpg --verify SHA256SUMS.gpg SHA256SUMS
sha256sum --ignore-missing --check SHA256SUMS
```

4. On Windows with GnuPG installed and the authenticated key present, run this equivalent in PowerShell in the download directory. Keep exactly one live-server amd64 ISO there.

```powershell
gpg --verify SHA256SUMS.gpg SHA256SUMS
if ($LASTEXITCODE -ne 0) { throw 'Signature verification failed.' }
$iso = @(Get-ChildItem -File 'ubuntu-24.04*-live-server-amd64.iso')
if ($iso.Count -ne 1) { throw 'Select exactly one Ubuntu Server ISO.' }
$digest = (Get-FileHash -Algorithm SHA256 $iso[0].FullName).Hash
$match = '^' + $digest + '\s+\*?' + [regex]::Escape($iso[0].Name) + '$'
if (-not (Select-String -Path SHA256SUMS -Pattern $match -Quiet)) {
    throw 'ISO name or digest differs from the signed list.'
}
```

## 3. Build the dedicated guest

1. In Manager select **New**, name the VM `allsafe-template-ubuntu-2404`, choose the verified ISO and select a manual installation. Create a new VDI under the provider account's template directory. Use the disk and memory settings above. Use a synthetic installer account, such as `builder01`.
2. If package installation needs internet access, use temporary guest NAT only while building the template. Leave router configuration alone. Use no port forwards, shares, shared clipboard, drag-and-drop, USB filters, serial/parallel forwarding, remote display, attached physical disks or lab credentials from other systems. Install the minimal Ubuntu Server 24.04 system and reboot.
3. At the **guest console**, run these commands in Bash from any directory. They install utilities referenced by the nine VM scenario prechecks. The nested Docker service and its socket belong entirely to the guest. [Ubuntu package management](https://ubuntu.com/server/docs/how-to/software/package-management/)

```bash
sudo apt-get update
sudo apt-get install -y python3 bash acl util-linux passwd gnupg gpgv apt-utils dpkg \
  cron nginx curl iproute2 iputils-ping dnsutils udhcpc dnsmasq-base \
  openssh-client openssh-server nftables netcat-openbsd fdisk udev lvm2 \
  e2fsprogs logrotate gzip docker.io build-essential dkms "linux-headers-$(uname -r)"
sudo systemctl enable --now docker
sudo systemctl disable --now ssh.socket ssh.service
sudo passwd root
```

Enter a unique guest-only password for `root`. Use the same value in the worker's private password file in step 5. The template has no remote SSH access requirement. Modern Ubuntu ships an SSH socket unit as well as a service. If a unit is absent, inspect `systemctl list-unit-files 'ssh*'` and disable the active base listener. The networking exercise starts its own isolated service inside the clone.

4. In the **guest**, while build networking is available, cache the Ubuntu image for the Docker inventory exercise. This digest is the Ubuntu base in this checkout's `lab/Dockerfile`. After a reviewed base update, use the updated digest. Run these commands at the guest console. Record the resulting image ID.

```bash
image='ubuntu@sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b'
sudo docker pull "$image"
sudo docker tag "$image" ubuntu:24.04
sudo docker image inspect ubuntu:24.04 --format '{{.Id}}'
```

5. In Manager select **Devices → Insert Guest Additions CD Image**. Use the image shipped with the installed host version. In the **guest** mount the virtual optical disk and run the installer. Reboot after installation. If the guest uses Secure Boot, follow the instructions for signing and enrolling guest kernel modules. Complete the driver check before enrollment. [Oracle Linux Guest Additions](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/guestadditions.html)

```bash
sudo mkdir -p /mnt/allsafe-additions
sudo mount -o ro /dev/sr0 /mnt/allsafe-additions
sudo sh /mnt/allsafe-additions/VBoxLinuxAdditions.run
sudo umount /mnt/allsafe-additions
sudo reboot
```

6. At the guest console verify the tools. The OS release shows 24.04, PID 1 is systemd, and the Guest Additions service is running. The required tools must resolve under the guest root login PATH. The catalog lists each scenario's exact preconditions. Keep learner-generated accounts, scenario directories and outputs out of the template.

```bash
. /etc/os-release
printf '%s %s\n' "$ID" "$VERSION_ID"
cat /proc/1/comm
sudo rcvboxadd status-kernel
pgrep -a VBoxService
sudo sh -ec 'for cmd in python3 bash getfacl setfacl setpriv useradd groupadd gpg gpgv gpgconf apt-ftparchive apt-cache dpkg-deb crontab systemctl nginx curl ss journalctl cmp systemd-cat logrotate gzip ip ping dig udhcpc dnsmasq timeout sshd ssh-keygen ssh-keyscan nft nc losetup sfdisk udevadm pvcreate vgcreate lvcreate lsblk lvs pvs mkfs.ext4 blkid findmnt blockdev docker; do command -v "$cmd"; done'
sudo systemctl poweroff
```

## 4. Seal and inspect the template

In Manager remove both the OS installation ISO and the Guest Additions ISO. Set adapter 1 to **Internal Network** with a template-only name. Disable every other adapter. Disable shared folders, clipboard, drag-and-drop, remote display, USB, audio, serial and parallel ports and nested virtualization. Use only the template's normal virtual disk. Check for raw disk descriptors, ISO media, shared or multiattach disks, host devices, and writable files outside the template directory. Remove any fixtures used during build testing. Keep the VM powered off. VirtualBox internal networking connects only VMs sharing that network name. Leave the learner clone's generated network name unique to its run. [Oracle networking modes](https://docs.oracle.com/en/virtualization/virtualbox/7.2/user/networkingdetails.html)

The registration UUID of the **new training template** is needed for the commands below. Inspect it first. All host commands run as the dedicated provider account from any directory. On Windows substitute `& $VBox` for `VBoxManage`.

```bash
VBoxManage list vms
VBoxManage showvminfo allsafe-template-ubuntu-2404 --machinereadable
```

Confirm that the name, UUID, configuration path, storage attachments, NIC settings, host input/output settings and powered-off state match the new training template. The marker in the next section explicitly enrolls the selected VM. Apply it only to this newly prepared template.

## 5. Configure the native worker

### Ubuntu Server, Bash

Run as the dedicated provider account from any directory. Replace the UUID placeholder with the verified value. Choose fresh directories used only by this deployment. Keep the private credential directory outside application data, clone folders, source control and backups.

```bash
export ALLSAFE_OPS_VBOXMANAGE="$(command -v VBoxManage)"
export ALLSAFE_OPS_VBOX_TEMPLATE='replace-with-template-uuid'
export ALLSAFE_OPS_VBOX_FOLDER="$HOME/allsafe-vbox-clones"
export ALLSAFE_OPS_VBOX_PASSWORD_FILE="$HOME/.config/allsafe-worker/guest-password"
install -d -m 700 "$ALLSAFE_OPS_VBOX_FOLDER" "$HOME/.config/allsafe-worker"
python3 - <<'PY'
from getpass import getpass
from os import O_CREAT, O_EXCL, O_WRONLY, environ, fdopen, open as osopen
p = getpass('Guest-only root password: ')
if not p or '\n' in p or '\r' in p:
    raise ValueError('Enter one nonempty line.')
with fdopen(osopen(environ['ALLSAFE_OPS_VBOX_PASSWORD_FILE'], O_WRONLY | O_CREAT | O_EXCL, 0o600), 'wb') as file:
    file.write(p.encode('utf-8'))
PY
"$ALLSAFE_OPS_VBOXMANAGE" setextradata "$ALLSAFE_OPS_VBOX_TEMPLATE" allsafe/template approved
"$ALLSAFE_OPS_VBOXMANAGE" getextradata "$ALLSAFE_OPS_VBOX_TEMPLATE" allsafe/template
```

### Windows 11, PowerShell

Run as the dedicated provider account from any directory. Replace the placeholder UUID. Create both directories in a local user profile, outside shared/sync folders. The following commands expect newly created deployment directories. Grant access only to the worker identity on the credential and clone directory. Stop if a new directory cannot be created or the ACL command fails.

```powershell
$env:ALLSAFE_OPS_VBOXMANAGE = Join-Path $env:ProgramFiles 'Oracle\VirtualBox\VBoxManage.exe'
$env:ALLSAFE_OPS_VBOX_TEMPLATE = 'replace-with-template-uuid'
$env:ALLSAFE_OPS_VBOX_FOLDER = Join-Path $env:LOCALAPPDATA 'Allsafe-VBox-Clones'
$privateDir = Join-Path $env:LOCALAPPDATA 'Allsafe-Worker-Secrets'
$me = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
foreach ($dir in @($privateDir,$env:ALLSAFE_OPS_VBOX_FOLDER)) {
    New-Item -ItemType Directory -Path $dir -ErrorAction Stop | Out-Null
    icacls $dir /inheritance:r /grant:r ("${me}:(OI)(CI)F")
    if ($LASTEXITCODE -ne 0) { throw "Check permissions for $dir" }
}
$env:ALLSAFE_OPS_VBOX_PASSWORD_FILE = Join-Path $privateDir 'guest-password'
py -3 -c "import os,getpass; p=getpass.getpass('Guest-only root password: '); assert p; f=open(os.environ['ALLSAFE_OPS_VBOX_PASSWORD_FILE'],'xb'); f.write(p.encode('utf-8')); f.close()"
if ($LASTEXITCODE -ne 0) { throw 'Credential file creation failed.' }
& $env:ALLSAFE_OPS_VBOXMANAGE setextradata $env:ALLSAFE_OPS_VBOX_TEMPLATE allsafe/template approved
& $env:ALLSAFE_OPS_VBOXMANAGE getextradata $env:ALLSAFE_OPS_VBOX_TEMPLATE allsafe/template
```

The last command should show `Value: approved`. Start the native worker from this configured session. Keep the same worker identity, working directory and application data path on restart. A service manager may hold the four non-secret settings. Only the private file holds the password.

## 6. Verify a real clone

1. Sign in, inspect provider status, and choose an eligible VirtualBox exercise. The enrollment marker alone does not verify guest boot or terminal connectivity.
2. Verify that a new `allsafe-<run UUID>` appears beneath the configured clone directory. Compare its VM UUID and disk attachments with the template. Leave the template powered off throughout.
3. Inspect the clone's settings. Check that adapter 1 uses the private internal network named after the clone. Check that all other adapters are disabled. Check for 1 vCPU and the memory listed in the catalog. Check that the clone has no shared folders or device passthrough. Run `VBoxManage showvminfo "<clone name>" --machinereadable` and `VBoxManage snapshot "<clone name>" list` on the host. The clean checkpoint should appear. Copy only sanitized findings into evidence.
4. Open the assigned browser terminal. Use `id`, `hostname`, `cat /etc/os-release` and `ip route` inside the guest. Check a typed command, paste, resize and reconnect. The guest terminal uses Guest Additions and Python inside the clone. It needs no inbound SSH port. A successful metadata query alone cannot verify terminal input.
5. Write a synthetic marker during a practice session. Reset through Allsafe Ops. Verify that the marker disappears and the exercise's starting state returns. Close the lab and check that the clone is removed while the template remains registered and unchanged.
6. Record host OS, VirtualBox and Guest Additions versions, scenario, pass/fail for each step, and timestamps in the acceptance record. If a check fails, pause generation. Verify clone ownership and review worker status before requesting recovery. Keep ambiguous VM files for manual review.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| Template appears in Manager but worker shows Not enrolled | Check the worker OS account, executable path, template UUID, VirtualBox registry and exact marker value. |
| Guest boot times out | Check available RAM and disk space, host driver installation, guest startup messages, VM power state and whether Guest Additions loaded. |
| Guest control authentication fails | Confirm the isolated guest account has its own password, verify its private worker file, and check Guest Additions service status. Keep SSH disabled during diagnosis. |
| Guest tool missing or repository operation times out | Correct the offline template, verify package availability, seal it again and use a new clone. The exercise network has no internet uplink. |
| VM reset or terminal input fails | Record the exact versions and failed action. Check the assigned clone's power state and Guest Additions. Keep the reservation until the worker verifies recovery. |
| Clone remains after interrupted provisioning | Compare UUID, path, attached media and the recorded run with the worker's ownership rules. Use application recovery once ownership is certain. Preserve unrelated VMs. |

The catalog verifier now exercises terminal input, hostname and PTY resizing on the first selected guest before taking its clean checkpoint. On an enrolled host run `python -m allsafe_ops.catalog.verify --provider virtualbox team-acl` for the short provider check. The full Ubuntu suite is `python -m allsafe_ops.catalog.verify --provider virtualbox`. For a Rocky template select only scenarios whose manifest lists the installed distribution. A terminal mismatch, timeout or state-check failure makes the command fail and invokes owned-clone cleanup.
