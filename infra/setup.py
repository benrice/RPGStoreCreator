"""Run from the repository root with signed-in AWS CLI v2 and GitHub CLI."""
import argparse
import json
import subprocess
import sys

REPO = "benrice/RPGStoreCreator"
WEST = "us-west-2"
EAST = "us-east-1"


def call(*args):
    return subprocess.check_output(args, text=True).strip()


def aws(*args, region=WEST):
    return json.loads(call("aws", *args, "--region", region, "--output", "json",
                           "--no-cli-pager"))


def deploy(region, name, filename, **params):
    path = "infra/" + filename + ".yml"
    subprocess.run(["aws", "cloudformation", "deploy", "--region", region,
                    "--template-file", path, "--stack-name", name,
                    "--capabilities", "CAPABILITY_IAM", "--no-fail-on-empty-changeset",
                    "--parameter-overrides", *[f"{k}={v}" for k, v in params.items()]],
                   check=True)
    stack = aws("cloudformation", "describe-stacks", "--stack-name", name,
                region=region)["Stacks"][0]
    return {o["OutputKey"]: o["OutputValue"] for o in stack["Outputs"]}


def main(apply):
    repo = json.loads(call("gh", "api", "repos/" + REPO))
    if repo["full_name"] != REPO or repo["default_branch"] != "main" or not repo["permissions"]["admin"]:
        sys.exit("Check the repository, main branch and GitHub admin access.")
    account = aws("sts", "get-caller-identity")["Account"]
    print(f"AWS account {account} | {REPO} | rpg.benrice.me", flush=True)
    arn = f"arn:aws:iam::{account}:oidc-provider/token.actions.githubusercontent.com"
    provider = aws("iam", "get-open-id-connect-provider",
                   "--open-id-connect-provider-arn", arn)
    if "sts.amazonaws.com" not in provider["ClientIDList"]:
        sys.exit("Existing GitHub OIDC provider needs the sts.amazonaws.com audience.")
    zones = [z["Id"].split("/")[-1] for z in aws("route53", "list-hosted-zones")["HostedZones"]
             if z["Name"] == "benrice.me." and not z["Config"]["PrivateZone"]]
    if len(zones) != 1:
        sys.exit("Expected exactly one public benrice.me hosted zone.")
    zone = zones[0]
    records = aws("route53", "list-resource-record-sets", "--hosted-zone-id", zone)
    existing = [r for r in records["ResourceRecordSets"] if r["Name"] == "rpg.benrice.me."]
    if existing:
        stacks = aws("cloudformation", "list-stacks")["StackSummaries"]
        if not any(s["StackName"] == "rpg-site" and s["StackStatus"] in
                   ("CREATE_COMPLETE", "UPDATE_COMPLETE", "UPDATE_ROLLBACK_COMPLETE") for s in stacks):
            sys.exit("Existing rpg.benrice.me records found outside the site stack.")
        resources = aws("cloudformation", "list-stack-resources", "--stack-name", "rpg-site")
        if not any(r["LogicalResourceId"] == "DNS" and r["ResourceType"] == "AWS::Route53::RecordSetGroup"
                   for r in resources["StackResourceSummaries"]):
            sys.exit("Cannot establish DNS ownership.")
    print(f"Hosted zone {zone}. Checked GitHub, DNS and existing OIDC provider.", flush=True)
    for region, file in [(EAST, "certificate"), (WEST, "site")]:
        aws("cloudformation", "validate-template", "--template-body",
            f"file://infra/{file}.yml", region=region)
    if not apply:
        print("Read-only checks passed. Run again with --apply to provision.")
        return
    cert = deploy(EAST, "rpg-certificate", "certificate", Zone=zone)
    site = deploy(WEST, "rpg-site", "site", Zone=zone, CertificateArn=cert["CertificateArn"],
                  OwnerId=repo["owner"]["id"], RepoId=repo["id"])
    for key, output in [("RPG_BUCKET", "Bucket"), ("RPG_DISTRIBUTION", "Distribution"),
                        ("RPG_ROLE_ARN", "RoleArn")]:
        subprocess.run(["gh", "variable", "set", key, "--repo", REPO,
                        "--body", site[output]], check=True)
    print("Infrastructure and GitHub variables ready. Merge the deployment PR.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    main(parser.parse_args().apply)
