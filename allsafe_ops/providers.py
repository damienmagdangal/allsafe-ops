"""Worker-only providers. Public requests never contain executable operations."""

import base64
import json
import os
import re
import subprocess
import time
import uuid
from pathlib import Path

import docker
from docker.errors import NotFound

IMAGE = "allsafe-ops-lab:1"
CAPS = ["CHOWN", "DAC_OVERRIDE", "FOWNER", "SETUID", "SETGID"]
MOUNTS = {
    "/etc": 12,
    "/root": 12,
    "/tmp": 24,
    "/run": 4,
    "/srv": 40,
    "/home": 12,
    "/opt": 8,
    "/var/tmp": 12,
    "/var/mail": 2,
    "/var/log": 6,
    "/var/lib/dpkg": 44,
    "/usr/local/bin": 4,
    "/usr/share/allsafe": 4,
    "/var/backups": 12,
}


class ProviderError(RuntimeError):
    pass


class DockerLab:
    def __init__(self, run, manifest):
        self.run = str(uuid.UUID(run))
        self.name = "allsafe-" + self.run
        self.spec = manifest
        self.api = docker.from_env(timeout=15)

    def owned(self):
        obj = self.api.containers.get(self.name)
        if obj.labels.get("org.allsafe.ops.run") != self.run:
            raise ProviderError("Ownership check failed.")
        return obj

    def provision(self):
        image = self.api.images.get(IMAGE)
        if image.labels.get("org.allsafe.ops.image") != "ubuntu-noble-1":
            raise ProviderError("Build the approved lab image first.")
        tmpfs = {p: f"rw,nosuid,nodev,size={n}m" for p, n in MOUNTS.items()}
        self.api.containers.create(
            image.id,
            name=self.name,
            hostname=self.spec["environment"]["hostname"],
            labels={"org.allsafe.ops.run": self.run},
            network_mode="none",
            read_only=True,
            tmpfs=tmpfs,
            cap_drop=["ALL"],
            cap_add=CAPS,
            security_opt=["no-new-privileges:true"],
            pids_limit=96,
            mem_limit="256m",
            memswap_limit="256m",
            nano_cpus=750000000,
            log_config=docker.types.LogConfig(
                type="local", config={"max-size": "1m", "max-file": "2"}
            ),
        )
        self.start()

    def start(self):
        obj = self.owned()
        obj.start()
        for _ in range(40):
            if obj.exec_run(["test", "-f", "/run/allsafe-ready"]).exit_code == 0:
                return
            time.sleep(0.1)
        raise ProviderError("Guest initialization timed out.")

    def stop(self):
        self.owned().stop(timeout=2)

    def inspect(self):
        obj = self.owned()
        host = obj.attrs["HostConfig"]
        if (
            host["NetworkMode"] != "none"
            or not host["ReadonlyRootfs"]
            or host["Privileged"]
            or host.get("Binds")
            or host.get("Devices")
        ):
            raise ProviderError("Guest isolation check failed.")
        return {
            "image": obj.attrs["Image"],
            "state": obj.status,
            "memory": host["Memory"],
            "cpus": host["NanoCpus"],
            "network": "none",
        }

    def snapshot(self):
        # All writable paths are tmpfs. A stop followed by start restores the pre-task image.
        return self.inspect()["image"]

    def restore(self, checkpoint):
        self.stop()
        self.start()
        if self.inspect()["image"] != checkpoint:
            raise ProviderError("Checkpoint image mismatch.")

    def execute(self, script):
        result = self.owned().exec_run(
            [
                "/usr/bin/timeout",
                "-k",
                "2",
                "25",
                "/bin/sh",
                "-ec",
                "exec >/dev/null 2>&1\n" + script,
            ],
            environment={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin"},
        )
        return result.exit_code == 0

    def terminal(self):
        obj = self.owned()
        self.inspect()
        runtime = self.api.api
        eid = runtime.exec_create(
            obj.id,
            ["/usr/bin/timeout", "-k", "2", "900", "/bin/bash", "-il"],
            stdin=True,
            tty=True,
            environment={"TERM": "xterm-256color"},
            workdir="/root",
        )["Id"]
        stream = runtime.exec_start(eid, socket=True, tty=True)
        return DockerTerminal(
            stream, lambda w, h: runtime.exec_resize(eid, height=h, width=w)
        )

    def destroy(self):
        try:
            self.owned().remove(force=True, v=True)
        except NotFound:
            pass
        try:
            self.owned()
        except NotFound:
            return
        raise ProviderError("Container still exists.")


class DockerTerminal:
    def __init__(self, stream, resize):
        self.stream = stream
        self.socket = getattr(stream, "_sock", stream)
        self.resize = resize

    def read(self):
        return self.socket.recv(8192)

    def write(self, data):
        self.socket.sendall(data)

    def close(self):
        import socket

        # Unix Docker attaches through a SocketIO wrapper. Closing that wrapper
        # alone releases its reference while the underlying socket stays open.
        # The Windows named-pipe SDK exposes the stream directly.
        if isinstance(self.socket, socket.socket):
            try:
                self.socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            finally:
                self.socket.close()
        if self.stream is not self.socket or not isinstance(self.socket, socket.socket):
            self.stream.close()


class VirtualBoxLab:
    """Use Guest Additions on a new full clone of an enrolled offline template."""

    def __init__(self, run, manifest):
        self.run = str(uuid.UUID(run))
        self.name = "allsafe-" + self.run
        self.spec = manifest
        self.binary = os.getenv("ALLSAFE_OPS_VBOXMANAGE", "VBoxManage")
        self.template = str(uuid.UUID(os.environ["ALLSAFE_OPS_VBOX_TEMPLATE"]))
        self.base = Path(os.environ["ALLSAFE_OPS_VBOX_FOLDER"]).resolve()
        self.creds = [
            "--username",
            "root",
            "--passwordfile",
            os.environ["ALLSAFE_OPS_VBOX_PASSWORD_FILE"],
        ]

    def call(self, *args, timeout=60, check=True):
        return subprocess.run(
            [self.binary, *args], capture_output=True, timeout=timeout, check=check
        )

    def info(self, name):
        output = self.call("showvminfo", name, "--machinereadable").stdout
        fields = {}
        for line in output.decode(errors="strict").splitlines():
            key, sep, value = line.partition("=")
            if sep:
                fields[key] = value.removeprefix('"').removesuffix('"')
        return fields

    def owned(self):
        info = self.info(self.name)
        cfg = info.get("CfgFile")
        if (
            not cfg
            or Path(cfg).resolve().parent != self.base / self.name
            or info.get("UUID") != self.run
        ):
            raise ProviderError("Guest path or UUID does not match the reserved clone.")
        return info

    def provision(self):
        info = self.info(self.template)
        if (
            info.get("VMState") != "poweroff"
            or any(k.startswith("SharedFolderName") for k in info)
            or any(
                re.fullmatch(r"(uartmode|lptmode)\d+", k)
                and value.lower().startswith(
                    ("host", "file", "server", "client", "tcp")
                )
                for k, value in info.items()
            )
        ):
            raise ProviderError(
                "Use a powered-off dedicated template without host shares or device forwarding."
            )
        if (
            self.call("getextradata", self.template, "allsafe/template").stdout.strip()
            != b"Value: approved"
        ):
            raise ProviderError("Template enrollment required.")
        if self.base.joinpath(self.name).exists():
            raise ProviderError("Clone folder already exists.")
        self.call(
            "clonevm",
            self.template,
            "--name",
            self.name,
            "--uuid",
            self.run,
            "--basefolder",
            str(self.base),
            "--register",
            timeout=900,
        )
        self.owned()
        args = [
            "--nic1",
            "intnet",
            "--intnet1",
            self.name,
            "--clipboard-mode",
            "disabled",
            "--drag-and-drop",
            "disabled",
            "--usb-ohci",
            "off",
            "--usb-ehci",
            "off",
            "--usb-xhci",
            "off",
            "--vrde",
            "off",
            "--audio-enabled",
            "off",
            "--nested-hw-virt",
            "off",
            "--cpus",
            "1",
            "--memory",
            str(min(3072, self.spec["resources"]["memory_mb"])),
        ]
        for n in range(2, 9):
            args += [f"--nic{n}", "none"]
        self.call("modifyvm", self.name, *args)
        self.start()
        host = self.spec["environment"]["hostname"]
        if not re.fullmatch(r"allsafe-[a-z0-9-]+", host) or not self.execute(
            "hostnamectl set-hostname " + host
        ):
            raise ProviderError("Guest hostname setup failed.")

    def start(self):
        self.inspect()
        self.call("startvm", self.name, "--type", "headless")
        for _ in range(40):
            if self.execute(":"):
                return
            time.sleep(2)
        raise ProviderError("Guest Additions timed out.")

    def stop(self):
        if self.owned().get("VMState") == "running":
            self.call("controlvm", self.name, "poweroff")

    def inspect(self):
        info = self.owned()
        if (
            info.get("nic1") != "intnet"
            or info.get("intnet1") != self.name
            or any(k.startswith("SharedFolderName") for k in info)
            or any(
                re.fullmatch(r"nic[0-9]+", k) and k != "nic1" and v != "none"
                for k, v in info.items()
            )
        ):
            raise ProviderError("VM isolation check failed.")
        return {
            "state": "running" if info.get("VMState") == "running" else "stopped",
            "network": "internal",
            "template": self.template,
            "memory_mb": self.spec["resources"]["memory_mb"],
        }

    def snapshot(self):
        self.inspect()
        self.call("snapshot", self.name, "take", "allsafe-clean", "--live", timeout=180)
        return "allsafe-clean"

    def restore(self, checkpoint):
        if checkpoint != "allsafe-clean":
            raise ProviderError("Unknown checkpoint.")
        self.stop()
        self.call("snapshot", self.name, "restore", checkpoint, timeout=180)
        if self.inspect()["state"] != "running":
            self.start()

    def execute(self, script):
        self.owned()
        return (
            self.call(
                "guestcontrol",
                self.name,
                "run",
                *self.creds,
                "--timeout",
                "30000",
                "--wait-stdout",
                "--wait-stderr",
                "--exe",
                "/bin/sh",
                "--",
                "-ec",
                "exec >/dev/null 2>&1\n" + script,
                check=False,
            ).returncode
            == 0
        )

    def terminal(self):
        self.inspect()
        return VBoxTerminal(self)

    def destroy(self):
        listing = self.call("list", "vms").stdout.decode(errors="replace")
        if f'"{self.name}"' in listing:
            self.stop()
            self.owned()
            self.call("unregistervm", self.name, "--delete", timeout=180)
        if (self.base / self.name).exists() or f'"{self.name}"' in self.call(
            "list", "vms"
        ).stdout.decode(errors="replace"):
            raise ProviderError("Clone cleanup needs operator review.")


GUEST_PTY = """import base64,fcntl,json,os,pty,select,socket,struct,sys,termios
path=sys.argv[1]
sock=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM)
os.umask(0o077)
sock.bind(path)
pid,fd=pty.fork()
if pid==0:
 os.environ['TERM']='xterm-256color'
 os.execv('/bin/bash',['bash','-il'])
try:
 while True:
  ready=select.select([sock,fd],[],[],900)[0]
  if not ready: break
  if fd in ready: os.write(1,os.read(fd,8192))
  if sock in ready:
   msg=json.loads(sock.recv(32768))
   if 'close' in msg: break
   if 'size' in msg: fcntl.ioctl(fd,termios.TIOCSWINSZ,struct.pack('HHHH',*msg['size'],0,0))
   if 'data' in msg: os.write(fd,base64.b64decode(msg['data']))
finally:
 os.close(fd)
 os.unlink(path)
"""


class VBoxTerminal:
    def __init__(self, lab):
        self.lab = lab
        self.path = "/run/allsafe-pty-" + uuid.uuid4().hex
        self.args = [
            "guestcontrol",
            lab.name,
            "run",
            *lab.creds,
            "--wait-stdout",
            "--exe",
            "/usr/bin/python3",
        ]
        self.proc = subprocess.Popen(
            [
                lab.binary,
                *self.args,
                "--timeout",
                "900000",
                "--",
                "-u",
                "-c",
                GUEST_PTY,
                self.path,
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=0,
        )
        for _ in range(20):
            if lab.execute("test -S " + self.path):
                return
            time.sleep(0.15)
        self.proc.terminate()
        raise ProviderError("Guest terminal timed out.")

    def read(self):
        return self.proc.stdout.read(8192)

    def send(self, obj):
        sender = "import socket,sys; s=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM); s.sendto(sys.argv[2].encode(),sys.argv[1])"
        self.lab.call(
            *self.args,
            "--timeout",
            "5000",
            "--",
            "-c",
            sender,
            self.path,
            json.dumps(obj),
            timeout=8,
        )

    def write(self, data):
        self.send({"data": base64.b64encode(data).decode()})

    def resize(self, w, h):
        self.send({"size": [h, w]})

    def close(self):
        try:
            self.send({"close": True})
        finally:
            self.proc.terminate()
            self.proc.wait(timeout=10)


def provider(name, run, manifest):
    return {"docker": DockerLab, "virtualbox": VirtualBoxLab}[name](run, manifest)


def health():
    status = {}
    try:
        api = docker.from_env(timeout=3)
        status["docker"] = (
            "Ready"
            if api.ping()
            and api.images.get(IMAGE).labels.get("org.allsafe.ops.image")
            == "ubuntu-noble-1"
            else "Unavailable"
        )
        api.close()
    except Exception:
        status["docker"] = "Unavailable"
    try:
        vm = VirtualBoxLab(str(uuid.uuid4()), {})
        status["virtualbox"] = (
            "Ready"
            if vm.call(
                "getextradata", vm.template, "allsafe/template", timeout=4
            ).stdout.strip()
            == b"Value: approved"
            else "Not enrolled"
        )
    except (KeyError, OSError, ValueError, subprocess.SubprocessError):
        status["virtualbox"] = "Not enrolled"
    return status
