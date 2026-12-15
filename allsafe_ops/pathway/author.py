"""Small constructors for the fixed question formats and official references."""

from . import question as q


def choice(prompt, key, other, why, hint):
    options = other.split("|")
    options.insert(len(prompt) % (len(options) + 1), key)
    return q(prompt, key, why, hint, options)


def multi(prompt, key, other, why, hint):
    options = key.split("|") + other.split("|")
    return q(
        prompt + " Select all that apply.",
        key.split("|"),
        why,
        hint,
        sorted(options),
        "multi",
    )


def order(prompt, sequence, why, hint):
    key = sequence.split("|")
    return q(prompt, key, why, hint, key[1:] + key[:1], "order")


def match(prompt, labels, sequence, why, hint):
    key = sequence.split("|")
    return q(prompt, key, why, hint, key[1:] + key[:1], "match", labels.split("|"))


def number(prompt, key, why, hint):
    return q(prompt, str(key), why, hint, kind="number")


def ip(prompt, key, why, hint):
    return q(prompt, key, why, hint, kind="cidr" if "/" in key else "ip")


def rfc(n):
    return "https://www.rfc-editor.org/rfc/rfc" + str(n) + ".html"


PVE = "https://pve.proxmox.com/pve-docs/pve-admin-guide.html#sysadmin_network_configuration"
PF = "https://docs.netgate.com/pfsense/en/latest/"
LINUX = "https://man7.org/linux/man-pages/man8/"
