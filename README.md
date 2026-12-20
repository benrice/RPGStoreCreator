# RPG Store Creator · v0.1.0

Open web/index.html in a browser. For a stable local origin run
`python -m http.server 8080 --directory web` and visit http://localhost:8080.
The browser stores one campaign locally. Clearing storage, changing origins or moving a local file can lose access to it. Use one tab. No character balances or shared multiplayer state yet.

## Table test

Compare Phandalin with Neverwinter. Sell a 40 gp jade idol to the village outfitter for 20 gp, reload, then buy it back. Try a Persuasion total at or above the displayed DC with a willing merchant. Check shop funds and history.

All prices and generation rules are editable house assumptions in web/index.html. Villages have two shops, towns four, cities six. Settlement size changes stock depth, quantity and purse. The DM decides whether a shop accepts a given item. Choose a catalog item or type a custom name and resale price. Offers start at half, with 10% improvement on a successful check. Totals round to copper, minimum one copper per unit.

## Tests

Run `node test_logic.cjs` for logic with simulated browser fields.
For the browser test install Playwright with `python -m pip install playwright`, run
`python -m playwright install chromium`, then `python test_market.py`.

## GitHub and AWS

To preserve the original commit and tag from the archive, clone the included bundle in a separate directory.

    git clone market.bundle rpg-store-creator
    cd rpg-store-creator
    git remote remove origin
    gh auth login
    gh repo create rpg-store-creator --private --source=. --remote=origin --push
    git push origin v0.1.0

The optional manual GitHub Actions workflow targets an existing dedicated S3 bucket behind CloudFront with index.html as the default root object. It overwrites the root index.html. Do not target an existing personal site. It creates no infrastructure. Configure repository variables MARKET_BUCKET, AWS_REGION and AWS_ROLE_ARN for a GitHub OIDC role limited to this repository's main branch and PutObject on that key. Run Deploy market to AWS on main. Check the CloudFront domain after cache expiry. Only the app is hosted. Browser data stays local.

## Next iterations

1. Choose edition and campaign pricing rules, add item rarity and shop-specific buying policies.
2. Add DM stock overrides, scheduled restocking by campaign date, and backup/restore.
3. If players shop independently, add authenticated campaigns, private merchant information and atomic server-side trades before sharing inventories.
