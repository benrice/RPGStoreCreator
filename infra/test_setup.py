import unittest
from unittest.mock import patch
import setup


class SetupTests(unittest.TestCase):
    def run_setup(self, apply, records):
        answers = [
            {"Account": "123456789000"},
            {"ClientIDList": ["sts.amazonaws.com"]},
            {"HostedZones": [{"Name": "benrice.me.", "Id": "/hostedzone/Z1",
                              "Config": {"PrivateZone": False}}]},
            {"ResourceRecordSets": records},
            {"StackSummaries": []} if records else {}, {}
        ]
        repo = '{"id":42,"owner":{"id":12},"default_branch":"main","full_name":"benrice/RPGStoreCreator","permissions":{"admin":true}}'
        with patch.object(setup, "call", return_value=repo), \
             patch.object(setup, "aws", side_effect=answers), \
             patch.object(setup, "deploy", side_effect=[{"CertificateArn": "cert"},
                 {"Bucket": "bucket", "Distribution": "dist", "RoleArn": "role"}]) as deploy, \
             patch.object(setup.subprocess, "run") as run:
            setup.main(apply)
            self.assertEqual(deploy.call_count, 2 if apply else 0)
            self.assertEqual(run.call_count, 3 if apply else 0)
            if apply:
                self.assertEqual(deploy.call_args.kwargs,
                    dict(OwnerId=12, RepoId=42, Zone="Z1", CertificateArn="cert"))

    def test_read_only(self):
        self.run_setup(False, [])

    def test_provision(self):
        self.run_setup(True, [])

    def test_existing_records(self):
        with self.assertRaisesRegex(SystemExit, "Existing"):
            self.run_setup(True, [{"Name": "rpg.benrice.me."}])


if __name__ == "__main__":
    unittest.main()
