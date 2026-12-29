# RPG Store Creator · v1.0.0

Open web/index.html in a browser. For a stable local origin run
`python -m http.server 8080 --directory web` and visit http://localhost:8080.
The browser stores one campaign locally. Clearing storage, changing origins or moving a local file can lose access to it. Use one tab. No character balances or shared multiplayer state yet.

## Table test

Compare Phandalin with Neverwinter. Sell a 40 gp jade idol to the village outfitter for 20 gp, reload, then buy it back. Enter an agreed price directly to record a negotiated deal. Check shop funds and history.

New settlements use the catalog snapshot in web/stock.js. Run
`python -m catalog.export` to refresh it after editing the catalog.
Villages get three shops, towns six and cities eight. Cities have two magic
shops and can include one legendary item per magic shop by DM choice.
Use the inventory search for a name, rarity, type or scroll level.
Existing settlements retain their stock. Create a new settlement to try
the new catalog. Offers start at half resale value. The DM can override
the per-item deal price without changing the stock price.

## Tests

Run `node test_logic.cjs` for logic with simulated browser fields.
For the browser test install Playwright with `python -m pip install playwright`, run
`python -m playwright install chromium`, then `python test_market.py`.

## Deploy to rpg.benrice.me

Run these commands in the repository root on your feature branch. Install
Python 3.10+, AWS CLI v2 and GitHub CLI. Use your AWS profile for the account
hosting benrice.me and sign in to gh with repository admin access. The account
must have the existing GitHub OIDC provider and public Route 53 zone.
Reserve the stack names rpg-certificate and rpg-site for this application.

    gh auth status
    aws sts get-caller-identity
    python infra/setup.py
    python infra/setup.py --apply

The first Python command is read-only. Verify the account before applying.
The second deploys the us-east-1 certificate and us-west-2 site stacks, then
sets RPG_ROLE_ARN, RPG_BUCKET and RPG_DISTRIBUTION on benrice/RPGStoreCreator.
It needs CloudFormation, ACM, Route 53, S3, CloudFront and IAM permissions.
CloudFront uses standard usage-based billing. S3 storage, requests and
invalidations can incur charges. The bucket retains old versions for 30 days.
The hostname is public and may show 403 until the first publish.

Open a PR into main. Require PRs and the check job under Settings > Rules
to block direct pushes. Every push to main, including a merge, runs checks
and publishes web/ after they pass. Manual runs on main are also supported.
Only put public assets in web/. The root Market-Ledger.html is ignored.
The publisher cannot delete old keys or manage infrastructure. Remove retired
files separately if necessary. Branch checks validate templates and run the
Node test. The publisher clears the CDN cache and compares the live page
with web/index.html. No campaign data moves between browsers.

For infrastructure edits, review the template diff and rerun setup with
--apply from the reviewed branch before merging dependent app changes.
If setup fails after provisioning, fix the reported issue and rerun.
Check stack events for errors. A stack in ROLLBACK_COMPLETE requires
intervention. If publication fails, check Actions, then retry on main.
Roll back the application by reverting the offending commit through a PR.
Deleting the site stack retains the bucket. Remove the certificate stack last.

## Next iterations

1. Choose edition and campaign pricing rules, add item rarity and shop-specific buying policies.
2. Add DM stock overrides, scheduled restocking by campaign date, and backup/restore.
3. If players shop independently, add authenticated campaigns, private merchant information and atomic server-side trades before sharing inventories.
