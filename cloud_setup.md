# Google Cloud Free Tier Setup Guide
**Discord Bot (Python/discord.py) + Flask Web App**

## What You Get (Free Forever)

| Resource | Amount |
|----------|--------|
| vCPU | 1 shared (e2-micro) |
| RAM | 1 GB |
| Storage | 30 GB |
| Network egress | 1 GB/month |
| External IP | Static, included |
| Expiry | Never |

> **Required regions:** You must use one of these or it won't be free:
> `us-west1` (Oregon), `us-central1` (Iowa), or `us-east1` (South Carolina)

---

## Part 1: Create Your Google Cloud Account

1. Go to [cloud.google.com](https://cloud.google.com)
2. Click **"Get started for free"**
3. Sign in with your Google account
4. Enter a credit card *(identity verification only — you won't be charged within free tier limits)*
5. Complete signup and land on the Google Cloud Console

---

## Part 2: Create Your Virtual Machine

1. Click the hamburger menu **☰** in the top left
2. Go to **Compute Engine → VM Instances**
3. If prompted, click **"Enable"** to enable the Compute Engine API *(takes about a minute)*
4. Click **"Create Instance"**
5. Give it a name like: `discord-bot`

### Region and Zone
- **Region:** Choose one of the free-eligible regions:
  - `us-west1` (Oregon)
  - `us-central1` (Iowa)
  - `us-east1` (South Carolina)
- **Zone:** Leave as the default for whichever region you pick

### Machine Configuration
- **Series:** E2
- **Machine type:** `e2-micro` *(the cost estimate on the right should show $0.00/month)*

### Boot Disk
- Click **"Change"**
- Operating System: **Ubuntu**
- Version: **Ubuntu 22.04 LTS**
- Boot disk type: **Standard persistent disk**
- Size: **30 GB** *(the free limit)*
- Click **"Select"**

### Networking
- **Virtual Cloud Network:** Leave as "Create new virtual cloud network"
- **Subnet:** Leave as "Create new public subnet"
- **Public IP Address:** Make sure **"Assign a public IPv4 address"** is set to **Yes**
  > This is critical — without it your bot and website won't be reachable from the internet

### Firewall
- Check **"Allow HTTP traffic"**
- Check **"Allow HTTPS traffic"**

6. Click **"Create"** and wait 1–2 minutes for the VM to start

---

## Part 3: Connect to Your Server

Google Cloud has a built-in browser SSH — no key files needed!

### Option A — Browser SSH Button (Easiest)
1. In the VM Instances list, find your `discord-bot` instance
2. Click the **"SSH"** button in the Connect column
3. A browser terminal opens — you're in! No key files, no extra setup.

### Option B — Termius (Polished)
A dedicated SSH client with a free tier and browser/desktop app.
Sign up at [termius.com](https://termius.com), then use your VM's external IP and the SSH key downloadable via the SSH dropdown menu.

### Option C — Terminal on Your Computer
1. Install Google Cloud CLI from [cloud.google.com/sdk](https://cloud.google.com/sdk)
2. Run:
```bash
gcloud compute ssh discord-bot --zone YOUR_ZONE
```

You should see a prompt like `your-username@discord-bot:~$` — you're in!

---

## Part 4: Install Python and Dependencies

Run these commands one at a time:

```bash
sudo apt update && sudo apt upgrade -y
```
*(This may take a few minutes)*

```bash
sudo apt install python3 python3-pip python3-venv git -y
```

After cloning your project in Part 5, you'll set up a virtual environment and install dependencies there. The commands are included in Part 5.

---

## Part 5: Clone Your Project from GitHub

Since your project is on GitHub, you can clone it directly to the server — no file uploads needed.

```bash
cd ~
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git bot
cd bot
```

Replace `YOUR_USERNAME` and `YOUR_REPO_NAME` with your actual GitHub username and repository name.

Then set up a virtual environment and install your dependencies:

```bash
cd ~/bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements_deploy.txt
```

> **Why a virtual environment?** Newer Ubuntu versions block system-wide pip installs to
> protect the OS. A virtual environment is an isolated space just for your project's packages.
> You'll see `(venv)` at the start of your prompt when it's active.

> **Note:** Your `.env` file with secrets should NOT be in your GitHub repo.
> You'll create that manually in the next step.

---

## Part 6: Set Up Your Secrets / Environment Variables

Your secrets are not stored in GitHub (and shouldn't be). Create a `.env` file manually on the server:

```bash
cd ~/bot
nano .env
```

In the text editor that opens, add your secrets:

```
DISCORD_BOT_SECRET=your_discord_token_here
TEACHER_URL=http://YOUR_EXTERNAL_IP:5000
DATABASE_URL=your_postgresql_connection_string_here
```

Save by pressing **Ctrl+X**, then **Y**, then **Enter**

### Where to find these values
- **DISCORD_BOT_SECRET** — from the [Discord Developer Portal](https://discord.com/developers/applications), under your bot's "Bot" tab → "Token"
- **TEACHER_URL** — your Google Cloud VM's external IP address (visible in VM Instances list), formatted as `http://YOUR_EXTERNAL_IP:5000`
- **DATABASE_URL** — your Neon (or other) PostgreSQL connection string

> **TEACHER_URL is important:** This controls the URL the bot posts when users run `!web`.
> Set it to your Google Cloud server's external IP so it points to your Flask app,
> not the old Replit deployment.

---

## Updating Your .env Values Later

To change any secret or environment variable after initial setup:

```bash
nano ~/bot/.env
```

Use the arrow keys to navigate to the line you want to change, edit the value, then save with **Ctrl+X → Y → Enter**.

After saving, restart the bot to pick up the new values:

```bash
pm2 restart teacher-bot --update-env
```

> **Important:** You must include `--update-env` any time you change `.env` values.
> A plain `pm2 restart` reuses the cached environment from when the process first started
> and will **not** pick up your changes.

### Common things you might need to update

| Variable | When to update |
|----------|---------------|
| `DISCORD_BOT_SECRET` | If you regenerate your bot token in Discord |
| `TEACHER_URL` | If your server's external IP changes, or you set up a domain |
| `DATABASE_URL` | If you move your database to a different host |
| `BOT_PREFIX` | If you want commands to use a different prefix (default is `!`) |

> **BOT_PREFIX tip:** The bot defaults to `!` (e.g. `!web`, `!cmds`). If you run a second copy
> of the bot for development on Replit, set `BOT_PREFIX=.` in Replit's Secrets so the two bots
> don't respond to the same commands at the same time.

> **Tip:** To quickly check your server's current external IP without leaving the terminal:
> ```bash
> curl ifconfig.me
> ```

---

## Part 7: Open the Firewall for Your Web App

Google Cloud manages firewall rules through VPC Firewall Rules:

1. In Google Cloud Console, click **☰**
2. Go to **VPC Network → Firewall**
3. Click **"Create Firewall Rule"**
4. Set the following:
   - **Name:** `allow-flask`
   - **Direction:** Ingress
   - **Action on match:** Allow
   - **Targets:** All instances in the network
   - **Source IPv4 ranges:** `0.0.0.0/0`
   - **Protocols and ports:** TCP, port `5000`
5. Click **"Create"**

Also run this in your SSH window to allow it through Ubuntu's internal firewall:

```bash
sudo iptables -I INPUT -p tcp --dport 5000 -j ACCEPT
```

---

## Part 8: Keep Your Bot Running 24/7 with PM2

Install PM2 — it keeps your app running and auto-restarts it if it crashes:

```bash
sudo apt install nodejs npm -y
sudo npm install -g pm2
```

Start your bot, pointing PM2 to your virtual environment's Python:

```bash
cd ~/bot
pm2 start main.py --name teacher-bot --interpreter ~/bot/venv/bin/python3
```

Make it restart automatically if the server reboots:

```bash
pm2 save
pm2 startup
```
*(Copy and run the command that PM2 outputs)*

### Useful PM2 Commands

```bash
pm2 status                             # Check if your bot is running
pm2 logs teacher-bot                   # View live logs
pm2 restart teacher-bot                # Restart after code changes
pm2 restart teacher-bot --update-env   # Restart AND reload .env changes
pm2 stop teacher-bot                   # Stop the bot
```

---

## Part 9: Updating Your Bot in the Future

The repository contains a GitHub Actions workflow at
[.github/workflows/deploy.yml](.github/workflows/deploy.yml). A successful push to `main`
automatically:

1. Checks out the repository on a GitHub runner.
2. Installs `requirements_deploy.txt`.
3. Compiles the project's Python files for syntax errors.
4. SSHs into the Google Cloud VM.
5. Runs `deploy.sh`, which pulls `main`, updates dependencies, restarts PM2, and saves the PM2 process list.

### 9.1 Create a dedicated deployment SSH key

Create a new key on the computer from which you administer the project. Do not reuse an
existing personal key and do not add a passphrase because GitHub Actions cannot answer an
interactive passphrase prompt.

On Windows PowerShell:

```powershell
ssh-keygen -t ed25519 -f "$env:USERPROFILE\.ssh\teacher-bot-deploy" -C "github-actions-deploy"
```

This creates two files:

| File | Purpose |
|------|---------|
| `teacher-bot-deploy` | Private key. Store only in GitHub Actions as `VM_SSH_KEY`. Never upload or commit it. |
| `teacher-bot-deploy.pub` | Public key. Add only to the VM. |

### 9.2 Add the public key to the VM

Connect to the VM through the Google Cloud SSH browser or an existing SSH connection.

First confirm whether an authorized-key file already exists:

```bash
ls -la ~/.ssh
test -f ~/.ssh/authorized_keys && echo "authorized_keys exists" || echo "authorized_keys is missing"
```

If the file is missing, or if it does not contain `github-actions-deploy`, create or edit it:

```bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
nano ~/.ssh/authorized_keys
```

Open `~/.ssh/teacher-bot-deploy.pub` on your Windows computer and copy its complete
single-line public-key content. It should look like:

```text
ssh-ed25519 AAAA... github-actions-deploy
```

Paste that complete contents into the VM's `~/.ssh/authorized_keys` file. The line starts with
`ssh-ed25519` and ends with `github-actions-deploy`.

Save the file and set the permissions:

```bash
chmod 600 ~/.ssh/authorized_keys
grep "github-actions-deploy" ~/.ssh/authorized_keys
```

Do not paste the private key here. The VM needs the `.pub` public key only.

Test the key from PowerShell:

```powershell
ssh -i "$env:USERPROFILE\.ssh\teacher-bot-deploy" YOUR_LINUX_USERNAME@YOUR_VM_IP
```

The first connection asks to confirm the VM's host fingerprint. Type `yes`.

You can find the Linux username by running `whoami` on the VM. The VM IP is the **External IP**
shown in **Compute Engine → VM instances**.

If SSH is configured to use Google Cloud OS Login, keys added only to a VM instance or
`~/.ssh/authorized_keys` may be ignored. In that case, add the public key through the
Google Cloud instance metadata or OS Login configuration rather than maintaining two
conflicting SSH configurations.

### 9.3 Configure GitHub repository secrets

In GitHub, open:

**wellheup/TeacherDiscordBot → Settings → Secrets and variables → Actions → Repository secrets**

Add four separate repository secrets:

| Secret name | Plain-text value |
|-------------|------------------|
| `VM_HOST` | Public VM IP, for example `34.53.83.79` |
| `VM_USER` | Linux username, for example `phillip_wellheuser` |
| `VM_SSH_KEY` | Complete contents of the private `teacher-bot-deploy` file |
| `VM_PORT` | SSH port, normally `22` |

Do not create a JSON or TSV object. Do not include labels such as `VM_HOST:` inside a value.

For `VM_SSH_KEY`, the value must contain the complete private-key file, including both lines:

```text
-----BEGIN OPENSSH PRIVATE KEY-----
-----END OPENSSH PRIVATE KEY-----
```

It must **not** contain the contents of `teacher-bot-deploy.pub`.

### 9.4 Verify the VM before the first deployment

Sign in to the VM and verify these requirements:

```bash
cd ~/bot
git status
git branch --show-current
git remote -v
pm2 status
test -f .env && echo ".env exists"
chmod +x ~/bot/deploy.sh
```

The checkout must be:

- Located at `~/bot`
- Connected to `https://github.com/wellheup/TeacherDiscordBot.git`
- On the `main` branch
- Free of important local changes that are not committed to GitHub

The app must have a PM2 process named `teacher-bot`, and `~/bot/.env` must contain the runtime
secrets. PM2 does not receive GitHub secrets or `.env` changes through the deployment workflow.

### 9.5 Deploy

Push a commit to `main`:

```bash
git add .
git commit -m "Describe the change"
git push origin main
```

Then open **Actions → Deploy teacher bot** in GitHub. The workflow will validate and deploy
automatically. You can also choose **Run workflow** to deploy the current `main` branch manually.

When the SSH step succeeds, the VM runs `deploy.sh`, which:

1. Fetches and checks out `main`.
2. Fast-forwards the checkout to the latest GitHub commit.
3. Creates `~/bot/venv` if necessary.
4. Installs `requirements_deploy.txt`.
5. Restarts `teacher-bot` with `pm2 restart --update-env`.
6. Saves the PM2 process list.

### 9.6 Check the deployment

On GitHub, open the completed workflow and check both the **validate** and **Deploy over SSH**
steps.

On the VM:

```bash
cd ~/bot
git log -1 --oneline
pm2 status
pm2 logs teacher-bot --lines 50
```

To perform a manual deployment from the VM:

```bash
cd ~/bot
bash ./deploy.sh
```

To roll back to a previous GitHub commit, identify the commit ID and deploy it deliberately:

```bash
cd ~/bot
git fetch origin main
git checkout <commit-id>
git reset --hard HEAD
source venv/bin/activate
pip install -r requirements_deploy.txt
pm2 restart teacher-bot --update-env
pm2 save
```

Do not use `git reset --hard` for routine maintenance. It deletes local tracked changes.

---

## Notes About Your Database

Your Replit PostgreSQL database stays accessible via its `DATABASE_URL` even after moving your bot to Google Cloud. The recommended approach:

- **Keep the database on Replit** — no migration needed
- Copy your `DATABASE_URL` into the `.env` file on Google Cloud (Part 6)
- Your bot will connect to Replit's database from Google's server

If you ever want to fully move off Replit, you can install PostgreSQL directly on the VM:

```bash
sudo apt install postgresql postgresql-contrib -y
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

Then update `DATABASE_URL` in your `.env` to point to `localhost`.

> **RAM note:** The e2-micro only has 1 GB RAM. Running both the Discord bot and Flask app
> together should be fine for light usage. If you notice slowdowns, consider hosting the
> Flask web app on [Render.com](https://render.com)'s free tier separately.

---

## Troubleshooting

**GitHub Actions reports `unable to authenticate`?**
- First check for the public key file on the VM:
  `test -f ~/.ssh/authorized_keys && echo exists || echo missing`
- If it is missing, create `~/.ssh/authorized_keys`, paste the complete contents of
  `teacher-bot-deploy.pub`, save it, and set permissions with `chmod 700 ~/.ssh` and
  `chmod 600 ~/.ssh/authorized_keys`.
- Verify `VM_USER` is the exact Linux account printed by `whoami` on the VM.
- Verify `VM_HOST` is the VM's current public IP address.
- Generate the public key from the private key with `ssh-keygen -y -f teacher-bot-deploy`.
- Put that public line in `~/.ssh/authorized_keys` on the VM with permissions `700` on
  `~/.ssh` and `600` on `~/.ssh/authorized_keys`.
- Verify `VM_SSH_KEY` contains the private key, including both
  `-----BEGIN OPENSSH PRIVATE KEY-----` and `-----END OPENSSH PRIVATE KEY-----`.
- Confirm the private and public fingerprints match. On Windows:
  ```powershell
  ssh-keygen -lf "$env:USERPROFILE\.ssh\teacher-bot-deploy.pub"
  ```
- On the VM:
  ```bash
  grep "github-actions-deploy" ~/.ssh/authorized_keys > /tmp/deploy.pub
  ssh-keygen -lf /tmp/deploy.pub
  rm /tmp/deploy.pub
  ```
- The SHA256 fingerprint printed by both commands must match exactly.
- Test the key from a local terminal before rerunning GitHub Actions:
  `ssh -i YOUR_PRIVATE_KEY_PATH YOUR_VM_USER@YOUR_VM_HOST`

**The workflow validates but deployment fails on `git pull`?**
- SSH into the VM and run `git status` in `~/bot`.
- Commit or move aside local tracked changes, then rerun the workflow.
- Verify `git branch --show-current` returns `main`.

**The deployment succeeds but the old code is still running?**
```bash
cd ~/bot
git log -1 --oneline
pm2 logs teacher-bot --lines 50
pm2 restart teacher-bot --update-env
```

**PM2 says the process does not exist?**
```bash
cd ~/bot
pm2 start main.py --name teacher-bot --interpreter ~/bot/venv/bin/python3
pm2 save
```

**Bot not starting?**
```bash
pm2 logs teacher-bot
```
Check for error messages in the output.

**Can't reach the website?**
- Double-check Part 7 (firewall rules in Google Cloud Console)
- Make sure Flask is running: `pm2 status`
- Try `http://YOUR_EXTERNAL_IP:5000` in your browser

**Running out of memory?**
```bash
free -h
```
If consistently low, consider moving the Flask web app to Render.com (free) and only running the bot here.

**VM stopped unexpectedly?**
- Google Cloud may stop free tier VMs if it detects no usage
- PM2's startup command (Part 8) will restart your bot automatically when the VM comes back online
- Log into Google Cloud Console and restart the VM manually if needed

**Need to re-clone after something breaks?**
```bash
cd ~
rm -rf bot
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git bot
cd bot
pip3 install -r requirements_deploy.txt
```
Then recreate your `.env` file (Part 6) and restart PM2 (Part 8).
