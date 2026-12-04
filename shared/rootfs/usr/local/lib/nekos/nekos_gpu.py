"""Which graphics card this PC has and which driver suits it. Shared by Nekos
Settings (Graphics page) and the note shown at the first sign-in.

A "kind" is one of:
    nvidia-current   NVIDIA card that NVIDIA's driver in Debian 13 supports
    nvidia-older     NVIDIA card that needs one of NVIDIA's older drivers
    nvidia-newer     NVIDIA card newer than the driver in Debian 13
    nvidia-unknown   NVIDIA card whose model could not be told from its name
    amd, intel       the driver is part of the system
    other            anything else (a virtual machine's display, for example)
"""
import os
import subprocess

from gi.repository import GLib

CHOICE_FILE = os.path.join(GLib.get_user_config_dir(), "nekos", "graphics-card")

# What the owner can pick in Nekos Settings > Graphics. "auto" goes by what
# was found in the PC.
CHOICES = (("auto", "Detected automatically"),
           ("nvidia-current", "NVIDIA: GTX 750 Ti, GTX 900 series and newer, up to RTX 40"),
           ("nvidia-older", "NVIDIA: GeForce 700 series and older"),
           ("nvidia-newer", "NVIDIA: RTX 50 series"),
           ("amd", "AMD Radeon"),
           ("intel", "Intel graphics"))

VENDORS = (("nvidia", "NVIDIA"), ("advanced micro", "AMD"), ("intel", "Intel"), ("vmware", "VMware"),
           ("innotek", "VirtualBox"), ("red hat", "Virtio"))


def out(cmd):
    try:
        return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout.strip()
    except OSError:
        return ""


def cards():
    """Every graphics card on the PCI bus as (name, driver, vendor), the one
    the screen started on first. vendor is "NVIDIA", "AMD", "Intel", ... """
    base = "/sys/bus/pci/devices"
    found = []
    try:
        slots = sorted(os.listdir(base))
    except OSError:
        slots = []
    for slot in slots:
        path = "%s/%s" % (base, slot)
        try:
            with open(path + "/class", encoding="utf-8") as fh:
                if not fh.read().startswith("0x03"):
                    continue
        except OSError:
            continue
        try:
            with open(path + "/boot_vga", encoding="utf-8") as fh:
                primary = fh.read().strip() == "1"
        except OSError:
            primary = False
        try:
            driver = os.path.basename(os.readlink(path + "/driver"))
        except OSError:
            driver = "none"
        fields = out(["lspci", "-mm", "-s", slot]).split('"')[1::2]
        vendor = fields[1] if len(fields) > 2 else ""
        device = fields[2] if len(fields) > 2 else "Graphics card"
        if "[" in device and "]" in device:
            device = device[device.index("[") + 1:device.rindex("]")]
        for needle, short in VENDORS:
            if needle in vendor.lower():
                vendor = short
                break
        found.append((not primary, slot, ("%s %s" % (vendor, device)).strip(), driver, vendor))
    return [(name, driver, vendor) for _order, _slot, name, driver, vendor in sorted(found)]


def nvidia_facts():
    """What nekos-nvidia knows: STATE, CARD, NAME, DRIVER, SECUREBOOT, SUPPORT, PANEL."""
    facts = {}
    for line in out(["nekos-nvidia", "status", "--machine"]).splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            facts[key] = value
    return facts


def detected_kind(facts, found):
    if facts.get("STATE", "no-card") != "no-card":
        return {"current": "nvidia-current", "older": "nvidia-older",
                "newer": "nvidia-newer"}.get(facts.get("SUPPORT"), "nvidia-unknown")
    vendor = found[0][2] if found else ""
    return {"AMD": "amd", "Intel": "intel"}.get(vendor, "other")


def main_name(facts, found):
    """The name of the card that matters: the NVIDIA one if there is one."""
    if facts.get("STATE", "no-card") != "no-card" and facts.get("NAME"):
        return facts["NAME"]
    return found[0][0] if found else "No graphics card found"


def read_choice():
    try:
        with open(CHOICE_FILE, encoding="utf-8") as fh:
            choice = fh.read().strip()
    except OSError:
        return "auto"
    return choice if choice in dict(CHOICES) else "auto"


def write_choice(choice):
    try:
        if choice == "auto":
            if os.path.exists(CHOICE_FILE):
                os.remove(CHOICE_FILE)
        else:
            os.makedirs(os.path.dirname(CHOICE_FILE), exist_ok=True)
            with open(CHOICE_FILE, "w", encoding="utf-8") as fh:
                fh.write(choice + "\n")
    except OSError:
        pass
