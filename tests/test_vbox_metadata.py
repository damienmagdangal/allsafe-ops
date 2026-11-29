"""Host-independent tests for the VBoxManage machine-readable contract."""

import os
import subprocess
import tempfile
import unittest
import uuid
from pathlib import Path
from unittest.mock import patch

from allsafe_ops.providers import ProviderError, VirtualBoxLab


class VBoxMetadata(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        with patch.dict(
            os.environ,
            ALLSAFE_OPS_VBOX_TEMPLATE=str(uuid.uuid4()),
            ALLSAFE_OPS_VBOX_FOLDER=tmp.name,
            ALLSAFE_OPS_VBOX_PASSWORD_FILE="unused",
        ):
            self.vm = VirtualBoxLab(
                str(uuid.uuid4()), {"resources": {"memory_mb": 1024}}
            )
        folder = Path(tmp.name) / self.vm.name
        self.fields = {
            "CfgFile": str(folder / "clone.vbox"),
            "UUID": self.vm.run,
            "VMState": "running",
            "nic1": "intnet",
            "intnet1": self.vm.name,
            "nic2": "none",
        }

    def inspect(self, newline):
        output = newline.join(f'{k}="{v}"' for k, v in self.fields.items()) + newline
        with patch.object(
            self.vm,
            "call",
            return_value=subprocess.CompletedProcess([], 0, output.encode(), b""),
        ):
            return self.vm.inspect()

    def test_owned_isolated_clone_on_lf_and_crlf(self):
        for newline in ("\n", "\r\n"):
            self.assertEqual(self.inspect(newline)["state"], "running")

    def test_other_uuid_field_cannot_substitute_for_registration(self):
        self.fields["hardwareUUID"] = self.fields.pop("UUID")
        with self.assertRaises(ProviderError):
            self.inspect("\r\n")

    def test_extra_adapter_or_shared_folder_rejected(self):
        for key, value in (
            ("nic8", "bridged"),
            ("SharedFolderNameMachineMapping1", "data"),
        ):
            with self.subTest(key=key):
                self.fields[key] = value
                with self.assertRaises(ProviderError):
                    self.inspect("\r\n")
                del self.fields[key]

    def test_clone_folder_must_belong_to_run(self):
        self.fields["CfgFile"] = str(self.vm.base / "another-guest" / "clone.vbox")
        with self.assertRaises(ProviderError):
            self.inspect("\n")
