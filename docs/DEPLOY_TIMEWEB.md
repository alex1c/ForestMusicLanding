# Deploy ForestMusicLanding to Timeweb (GitHub Actions)

Manual, repeatable production deploy for **forest-music.ru** on the existing
Timeweb Ubuntu/Apache host.

| Item | Value |
| --- | --- |
| Workflow | [`.github/workflows/deploy-timeweb.yml`](../.github/workflows/deploy-timeweb.yml) |
| Trigger | `workflow_dispatch` only (no push auto-deploy) |
| Server IP | `185.154.194.26` |
| SSL vhost file (validation) | `/etc/apache2/sites-available/forest-music.ru-ssl.conf` |
| Transfer | `rsync -rltz --omit-dir-times --chmod=D755,F644` **without** `--delete` (not `-avz`); excludes `apps/`, `web/`, `experience/`, `.well-known/` |

This workflow does **not** change DNS, SSL certificates, CDN, Apache vhost
files, or other websites on the shared server.

> The older untracked Stage 2 migration script (`timeweb-forest-music-stage2*`)
> rewrites Apache and wipes DocumentRoot. It is **not** used here.

---

## Required GitHub Actions Secrets

Repository → Settings → Secrets and variables → Actions:

| Secret | Example / notes |
| --- | --- |
| `DEPLOY_SSH_HOST` | Must be `185.154.194.26` (workflow enforces this) |
| `DEPLOY_SSH_USER` | Deploy Linux user with SSH key auth (prefer non-root if possible) |
| `DEPLOY_SSH_PRIVATE_KEY` | Full private key PEM (including `BEGIN` / `END` lines). Never commit. |
| `DEPLOY_DEST_PATH` | Absolute DocumentRoot from the **active** SSL vhost, e.g. `/var/www/forest-music.ru/public` |

### How to set `DEPLOY_DEST_PATH` (one-time, on the server)

```bash
sudo awk 'tolower($1)=="documentroot"{print $2; exit}' \
  /etc/apache2/sites-available/forest-music.ru-ssl.conf
```

Copy that exact path into the `DEPLOY_DEST_PATH` secret. The workflow refuses
to deploy if the secret does not match Apache’s DocumentRoot.

---

## One-time SSH preparation (owner)

Do **not** create or install keys without owner approval. Outline only:

1. On your workstation, generate a dedicated deploy key (ed25519 recommended):

   ```bash
   ssh-keygen -t ed25519 -f forest-music-deploy -C "gha-forest-music-deploy" -N ""
   ```

2. Install **only the public** key on Timeweb for `DEPLOY_SSH_USER`
   (`~/.ssh/authorized_keys`). Restrict with `from=` / `command=` if desired.

3. Ensure the deploy user (`deploy-forest`) can:

   - Read `/etc/apache2/sites-available/forest-music.ru-ssl.conf`
   - **Write the DocumentRoot directory** (create/replace files). Existing files
     may stay `www-data:www-data` mode `644`; rsync replaces via temp+rename, so
     the **directory** must be group-writable for `www-data` (deploy user in that
     group). Do not use `rsync -a` / `-avz` (owner/group/perms → EPERM).
   - Create backups under `/var/backups/forest-music.ru/` **or** fall back to
     `~/backups/forest-music.ru/` (workflow script does this automatically)

4. Put the **private** key contents into GitHub secret `DEPLOY_SSH_PRIVATE_KEY`.

5. Host keys for `185.154.194.26` are pinned in
   [`.github/deploy/known_hosts`](../.github/deploy/known_hosts).

---

## Deployment trigger

1. Open **Actions → Deploy to Timeweb → Run workflow**.
2. Set **confirm** to exactly `deploy`.
3. Run. Monitor logs (private key is never printed).

Local equivalent is intentionally not automated; production goes through GHA.

---

## What the workflow does

1. `npm ci` → `typecheck` → `lint` → `build`
2. Verifies privacy artifacts exist under `dist/privacy/`
3. Validates secrets + SSH key + host pin
4. On server: match `DEPLOY_DEST_PATH` to SSL vhost DocumentRoot; require existing `index.html`
5. Backup: `tar` of live DocumentRoot into `/var/backups/forest-music.ru/public-*.tgz` (**no live delete**)
6. `rsync -rltz --omit-dir-times --chmod=D755,F644` of `dist/` → DocumentRoot (**no `--delete`**). Excludes server-owned trees listed in [`.github/deploy/rsync-exclude.txt`](../.github/deploy/rsync-exclude.txt) (`apps/`, `web/`, `experience/`, `.well-known/`). Deploys `index.html`, `assets/`, `privacy/`, and root static files only.
7. HTTPS checks (fail job if any mandatory URL ≠ 200):
   - `/`
   - `/privacy/`
   - `/privacy/hexonica/`
   - `/privacy/hexonica/ru.html`
   - `/privacy/shiftcalendar/`
   - `/privacy/shiftcalendar/ru.html`
   - `/privacy/knitcounter/`
   - `/privacy/knitcounter/ru.html`
   - `/privacy/morse-trainer/`
   - `/privacy/morse-trainer/ru.html`
   - `/privacy/privacy.css`
   - plus font + logo smoke checks

---

## Rollback (owner, on server)

Find the backup path in the workflow artifact `validate-backup-report.txt`
(`BACKUP_TGZ=...`).

Safe restore **without** `rm -rf` on the live tree:

```bash
BACKUP_TGZ=/var/backups/forest-music.ru/public-YYYYMMDDTHHMMSSZ.tgz
DEST="$(sudo awk 'tolower($1)=="documentroot"{print $2; exit}' \
  /etc/apache2/sites-available/forest-music.ru-ssl.conf)"

# Stage restore next to live, then swap directories (keeps a copy of the failed deploy).
TS=$(date -u +%Y%m%dT%H%M%SZ)
sudo mkdir -p "${DEST}.restore-${TS}"
sudo tar -C "${DEST}.restore-${TS}" -xzf "${BACKUP_TGZ}"
sudo mv "${DEST}" "${DEST}.failed-${TS}"
sudo mv "${DEST}.restore-${TS}" "${DEST}"
# Fix ownership if your Apache user requires it, e.g.:
# sudo chown -R www-data:www-data "${DEST}"
```

Verify:

```bash
curl -sI https://forest-music.ru/ | head -n 1
curl -sI https://forest-music.ru/privacy/ | head -n 1
```

---

## Out of scope / blockers until secrets exist

- Secrets not configured → workflow fails at “Require deploy secrets”
- Deploy user cannot read SSL vhost or write DocumentRoot / backup dir
- First production run not executed from this documentation step

## Hexonica Ads privacy only (Phase 5.1)

Use the existing pinned host, SSH secrets, destination validation and backup.
The `hexonica-ads-privacy` scope restricts rsync with a checked two-file manifest:

- `public/privacy/hexonica/googleplay-ads/index.html`
- `public/privacy/hexonica/googleplay-ads/ru.html`

Only those files are transferred from `dist/` into the validated DocumentRoot.
No homepage, RELEASE_SHA.txt, other policies, apps, keys or Apache settings are
replaced. The normal `site` scope remains the default. The dry-run rejects any
unrelated transfer. The legacy untracked Stage 2 migration is never used.

```powershell
gh workflow run deploy-timeweb.yml --repo alex1c/ForestMusicLanding --ref main -f confirm=deploy -f scope=hexonica-ads-privacy -f note=Hexonica-Phase-5.1
```

After completion verify HTTP 200 and exact HTML hashes for both policy URLs.
The game repository retains the reviewed source policies and release report.

## Nonogram privacy publication (Phase 5.2-A)

Scope `nonogram-privacy` uses the existing pinned SSH/DocumentRoot validation, backup, no-delete rsync and concurrency guard. Exactly three allowlisted paths: privacy/index.html, privacy/nonogram/index.html, privacy/nonogram/ru.html. No app-ads.txt, homepage, assets, Apache or other policy transfer.

The local index also includes unpublished Water Sort draft cards. This scope therefore runs `scripts/prepare-nonogram-privacy-index.py`: it verifies current live index bytes against the reviewed `.github/deploy/nonogram-privacy-index-baseline.html` and adds only the Nonogram card. All existing live index bytes remain unchanged; other local drafts remain unpublished. Drift aborts before SSH/deployment. Other scopes keep their existing behavior. Do not rerun this one-time insertion after deployment without reviewing/updating its baseline and idempotency requirements.

`gh workflow run deploy-timeweb.yml --repo alex1c/ForestMusicLanding --ref main -f confirm=deploy -f scope=nonogram-privacy -f note=Nonogram-Phase-5.2-A`

Final step compares exact live HTML bytes with all three staged files. Application-side report retains run URL, source SHA, HTTP/MIME/SHA evidence and app-ads.txt preservation. No GitHub Pages compatibility policy is deployed; Nonogram's app link migrates to this domain (RU ru.html, all other UI languages English).

## Nonogram privacy analytics-default update (scope `nonogram-privacy-update`)

Two files only: `privacy/nonogram/index.html` and `privacy/nonogram/ru.html`, listed in `.github/deploy/nonogram-privacy-update-files.txt`. Dry-run guard rejects any other path; verify step compares live bytes with `dist/`. `privacy/index.html` and other pages are not in scope.

`gh workflow run deploy-timeweb.yml --repo alex1c/ForestMusicLanding --ref main -f confirm=deploy -f scope=nonogram-privacy-update -f note=Nonogram-privacy-analytics-default`

Run [51786043820](https://github.com/alex1c/ForestMusicLanding/actions/runs/51786043820), source `689709a`. Earlier runs `51785427698` (and its rerun) failed at SSH connect to the old IP before any upload.

Timeweb server IP changed to `185.154.194.26`. The ed25519 host key was verified unchanged (`SHA256:rtlbV24…K8s`), so only the address was updated in `known_hosts`, the workflow host check and this doc. The `DEPLOY_SSH_HOST` secret was set to the new address.


## Ozon G04 rich-content images only

Scope `ozon-g04-rich-images` publishes exactly three PNG assets from
`public/media/ozon/zippers/g04/v1/`. The checked file list is
`.github/deploy/ozon-g04-rich-images-files.txt`.

It keeps the existing pinned SSH host, secret handling, DocumentRoot validation,
remote backup, concurrency guard and no-delete rsync. The dry-run rejects every
unrelated transfer. Homepage, app assets, privacy policies, RELEASE_SHA.txt,
other media, Apache and DNS are not transferred or changed by this scope.
Only the three image URLs are checked for PNG MIME and byte equality with dist;
the other scopes retain their existing HTTP checks.

These are shared explanatory illustrations, not photographs of a particular
zipper. Product gallery images and Ozon product data are not managed by this
repository. The images are versioned at v1; publish later revisions under a new
version rather than silently replacing the bytes used by a published rich block.

```powershell
gh workflow run deploy-timeweb.yml --repo alex1c/ForestMusicLanding --ref main -f confirm=deploy -f scope=ozon-g04-rich-images -f note=Ozon-G04-one-card-rich-pilot
```


### Ozon jacket rich image only

Scope `ozon-jackets-rich-images` uploads only `media/ozon/zippers/jackets/v1/04_one_two_sliders.png`. Existing G04 images are reused by their SHA-256 and public URLs. No drafts or full-site release is included. The existing server backup, path guard, no-delete rsync and byte/MIME checks apply.


### Ozon metal/special rich illustrations

Scope `ozon-metal-special-rich-images` publishes only the two allowlisted warm-finish and water-resistant PNGs. Existing images are reused by SHA-256. The unverified nickel palette and ambiguous concealed/reverse illustration are excluded, as are drafts. Existing backup, no-delete rsync and byte/MIME checks remain active.


### Remaining Ozon rich image

Scope `ozon-remaining-rich-image` publishes only `media/ozon/zippers/rich-library/v1/10_bags_pockets.png`. Shared assets are reused by SHA-256; the rejected nickel palette and drafts are excluded. Existing backup, no-delete rsync, path guard and byte/MIME verification remain active.


### Drumstick rich infographics

Scope `ozon-drumsticks-rich-images` publishes only the three allowlisted PNGs under `media/ozon/drumsticks/v1/`. Existing backup, no-delete rsync, dry-run path guard and exact byte/MIME verification remain active. No drafts or other site content is deployed.


### Recorder rich infographics

Scope `ozon-recorders-rich-images` publishes only the three allowlisted PNGs under `media/ozon/recorders/v1/`. Existing backup, no-delete rsync, dry-run path guard and exact byte/MIME verification remain active. No drafts or other site content is deployed.


### Tuning key rich infographics

Scope `ozon-tuning-keys-rich-images` publishes only the four allowlisted PNGs under `media/ozon/tuning-keys/v1/`. Existing backup, no-delete rsync, dry-run path guard and exact byte/MIME verification remain active. No drafts or other site content is deployed.


### Bag bottom rich infographics

Scope `ozon-bag-bottoms-rich-images` publishes only the three allowlisted PNGs under `media/ozon/bag-bottoms/v1/`. Existing backup, no-delete rsync, dry-run path guard and exact byte/MIME verification remain active. No drafts or other site content is deployed.


### Eternal ring rich infographics

Scope `ozon-eternal-rings-rich-images` publishes only the three allowlisted PNGs under `media/ozon/eternal-classic-rings/v1/`. Existing backup, no-delete rsync, dry-run path guard and exact byte/MIME verification remain active. No drafts or other site content is deployed.


### Guitar tuner rich infographics

Scope `ozon-guitar-tuners-rich-images` deploys only six allowlisted PNGs under `media/ozon/guitar-tuners/v1/`. No drafts, site release or deletion. Existing backup, rsync dry-run path checks and exact MIME/byte checks remain enabled.


### Musical accessory rich infographics

Scope `ozon-musical-accessories-rich-images` deploys only five allowlisted PNGs under `media/ozon/musical-accessories/v1/`. No drafts, site release or deletion. Existing backup, rsync dry-run path checks and exact MIME/byte checks remain enabled.


### Musical accessory rich infographics

Scope `ozon-jewelry-stage1-rich-images` deploys only four allowlisted PNGs under `media/ozon/jewelry-common/v1/`. No drafts, site release or deletion. Existing backup, rsync dry-run path checks and exact MIME/byte checks remain enabled.


### Guitar tuner rich infographics

Scope `ozon-ykk-sliders-rich-image` deploys only one allowlisted PNGs under `media/ozon/ykk-sliders/v1/`. No drafts, site release or deletion. Existing backup, rsync dry-run path checks and exact MIME/byte checks remain enabled.
