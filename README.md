# soundClaudio

The hub for Marco's record-shop tools. It is one place that links three apps and a website:

| Part | What it does | Where it runs |
|---|---|---|
| **labClaudio** (`labClaudio/`) | Prints vinyl labels (artist, title, BPM scale) on a DYMO label printer, fills in missing BPMs by tap tempo | On your Mac, in your web browser at <http://127.0.0.1:8766/> |
| **trackClaudio** (`trackClaudio/`) | djAdmin tracker: orders, arrivals, totals (Google Apps Script backend) | Online, nothing to install |
| **crateClaudio** (`crateClaudio/`) | Shelving: which record goes in which cube (coming soon; today it is the Shelves page inside labClaudio) | On your Mac, inside labClaudio |
| **The website** (`site/`, `worker/`, `wrangler.jsonc`) | The djAdmin website (Cloudflare worker named `djadmin`); `site/hub.html` is a start page linking everything | Online at <https://djadmin.marco-peira.workers.dev/> (login required) |

**Most people only need to install labClaudio.** The website and the tracker are online: you just need a login.

> **Just want to install labClaudio?** Go to the public page **<https://github.com/mrc107/labclaudio>** and follow its README.
> No GitHub account, Terminal or invitation needed. This hub repo is for maintainers and Way B.

---

## Contents

1. [Before you start: what you need](#1-before-you-start-what-you-need)
2. [Choose your way to install](#2-choose-your-way-to-install)
3. [Way A: the double-click installer (recommended, no Terminal)](#3-way-a-the-double-click-installer-recommended-no-terminal)
4. [Way B: install from the source code (uses Terminal, step by step)](#4-way-b-install-from-the-source-code-uses-terminal-step-by-step)
5. [Check that it works](#5-check-that-it-works)
6. [Update, repair, uninstall](#6-update-repair-uninstall)
7. [Problems and fixes](#7-problems-and-fixes)
8. [Words used in this guide](#8-words-used-in-this-guide)
9. [For maintainers](#9-for-maintainers)
10. [Licence](#licence)

---

## 1. Before you start: what you need

### Always needed

| Requirement | Why | How to get it |
|---|---|---|
| A **Mac** with macOS 10.13 High Sierra or newer (Intel or Apple Silicon) | labClaudio runs on the Mac | Apple menu  > About This Mac shows your version |
| About **6 GB free disk space** (Way B; Way A needs under 1 GB) | Way B downloads Docker and the label-drawing image | Apple menu  > About This Mac > Storage |
| An internet connection | Downloads, and Discogs lookups while you use the app | |
| A **GitHub account with access** to the soundClaudio repositories | The code is private. Without access the download links show "404 Not Found" | Create a free account at <https://github.com/signup>, then ask Marco to invite you. Accept the invitation e-mail |
| A **Discogs account** and a **personal access token** | labClaudio reads your record collection from Discogs | Sign up at <https://www.discogs.com>. The installer opens the token page for you (<https://www.discogs.com/settings/developers> > *Generate new token*) |
| A custom field called **BPM** in your Discogs collection | The app stores each track's BPM there | On discogs.com: Collection > Customize > Add Field, name it `BPM`. The installer warns you if it is missing |

### Optional

| Requirement | Why |
|---|---|
| A **DYMO label printer** with a 29 mm or 36 mm roll | To print the labels. Without it you still get PDFs you can print on paper |
| **Rekordbox** with your music library | The most precise BPMs are read from it (read-only; Rekordbox must be closed) |
| A **microphone** or audio interface | Only for the experimental "measure BPM with the microphone" mode. Tap tempo needs nothing |
| Access to the **djAdmin website** | Ask Marco to add your e-mail to the website login |

### Software that Way B installs (Way A needs none of these)

You do **not** need to know these tools. Section 4 installs each one, step by step. They are listed so you know what ends up on your Mac.

| Tool | What it is | Installed with |
|---|---|---|
| **Xcode Command Line Tools** (includes **git**) | Apple's free developer tools; git downloads the code | `xcode-select --install` |
| **Homebrew** | The standard "app store" for command-line tools on macOS | The command on <https://brew.sh> |
| **GitHub CLI** (`gh`) | Logs you in to GitHub so private code can be downloaded | `brew install gh` |
| **uv** | Creates the Python environments (Python 3.12 is fetched automatically) | `brew install uv` |
| **Docker** + **Colima** | Run the label generator in a small Linux box with the exact fonts it needs | `brew install docker colima` |
| **Node.js** (maintainers only) | Website tests and deploys | `brew install node` |

---

## 2. Choose your way to install

| | Way A: double-click installer | Way B: from source code |
|---|---|---|
| Terminal needed | **No** | Yes (every command is given and explained) |
| Extra software | None: the app carries its own Python | git, Homebrew, uv, Docker, Colima |
| Gets updates | Download the new installer and press *Update / repair* | One command (`git pull`) |
| Best for | **Using** labClaudio | Changing the code, or the newest version before a release |
| Time | About 5 minutes | About 30 minutes the first time |

**Not sure? Use Way A.**

---

## 3. Way A: the double-click installer (recommended, no Terminal)

**Use the public labClaudio page: <https://github.com/mrc107/labclaudio>.** It is public (no GitHub account or invitation needed)
and its README is the full, beginner-friendly install guide, screen by screen. Short version:

1. Open <https://github.com/mrc107/labclaudio/releases/latest>. Do **not** use the green "Code" button: it downloads source code, not the installer.
2. Under *Assets*, click **`Install-labClaudio-<version>.zip`** (for example `Install-labClaudio-0.1.7.zip`). You only need that one file.
   * On a Mac with macOS 10.13 to 14 where the app does not start, use `labClaudio-legacy-<version>.zip` instead: see INSTALL.md on the public page.
3. Open your **Downloads** folder and **double-click the zip**. An app called **Install labClaudio** appears next to it (no folder).
4. **Open Install labClaudio.** The first time, macOS refuses, because the app is not signed with a paid Apple certificate:
   * **macOS 10.13 to 14:** right-click (or Control-click) the app > **Open** > **Open**.
   * **macOS 15 and later:** press *Done*, open  > **System Settings > Privacy & Security**, scroll down to *"Install labClaudio" was blocked* and press **Open Anyway**. Then open the app again.
5. Your browser opens the installer page. Press **Install** and follow it (Discogs token, label size). At the end press *Open labClaudio* and bookmark <http://127.0.0.1:8766/>.

Older installs (the app used to be called *djadmin-labels*) are moved to the new names automatically, with a backup.

> The installer on the Releases page is rebuilt when a new version is released, so it can be a few days behind the code. Way B always has the newest code.

---

## 4. Way B: install from the source code (uses Terminal, step by step)

### 4.0 How to use Terminal (2 minutes)

* **Open Terminal:** press **⌘ Command + Space**, type `Terminal`, press **Return**. A window with a blinking cursor appears.
* **Run a command:** copy one grey box below, paste it into Terminal (**⌘ V**) and press **Return**. Wait until the cursor comes back (the line ending in `%`) before the next command.
* **Typing a password:** when asked for your Mac password, type it and press Return. **Nothing appears while you type**, not even dots. That is normal.
* **Lines starting with `#`** in the boxes are comments for you to read; Terminal ignores them.
* **Stop a command** that hangs: press **Control + C**.
* Read what a command does before running it. Every step below explains it.

### 4.1 Install Apple's Command Line Tools (this gives you git)

```sh
xcode-select --install
```

* `xcode-select` manages Apple's developer tools; `--install` downloads the free Command Line Tools, which include **git**.
* A window pops up: press **Install** and accept the licence. It takes 5 to 15 minutes.
* If Terminal says *"command line tools are already installed"*, you already have them: go on.

Check it worked:

```sh
git --version
```

You should see something like `git version 2.39.5`. Any version number is fine.

### 4.2 Install Homebrew

Homebrew installs the other tools with one command each.

1. Go to <https://brew.sh> and copy the command shown under *Install Homebrew* (it starts with `/bin/bash -c "$(curl -fsSL ...`). Copying it from brew.sh itself makes sure you get the current, official one.
2. Paste it into Terminal and press Return. Enter your Mac password when asked (nothing appears while typing). Press Return again when it asks to continue.
3. **On Apple Silicon Macs (M1, M2, M3, M4…)** Homebrew ends with *"Next steps"* and two or three commands starting with `echo` and `eval`. **Copy and run those too**, otherwise your Mac will not find `brew`.
4. Close the Terminal window and open a new one, then check:

```sh
brew --version
```

You should see `Homebrew 4.x.x` or newer.

### 4.3 Install the tools labClaudio needs

```sh
brew install gh uv docker colima
```

* `brew install` downloads and installs the named tools:
  * `gh`: GitHub's command-line tool, to log in to GitHub;
  * `uv`: creates the Python environments (it downloads Python 3.12 by itself; you do not need to install Python);
  * `docker` + `colima`: run the label generator in a small Linux box. Colima is the free engine; you do **not** need Docker Desktop.

This takes a few minutes. Then start the Linux box (the first start downloads about 1 GB):

```sh
colima start
```

* Colima keeps running in the background until you restart the Mac. After a restart, run `colima start` again before printing labels (the app tells you if Docker is not running).

### 4.4 Log in to GitHub

```sh
gh auth login
```

Answer the questions with the arrow keys and Return:

1. *Where do you use GitHub?* > **GitHub.com**
2. *Preferred protocol?* > **HTTPS**
3. *Authenticate Git with your GitHub credentials?* > **Yes**
4. *How would you like to authenticate?* > **Login with a web browser**
5. Copy the 8-character code it shows, press Return, paste the code in the browser page that opens, and press *Authorize*.

Terminal then says *"Logged in as <your name>"*. This lets git download the private code without asking for passwords.

### 4.5 Download soundClaudio

```sh
cd ~
gh repo clone mrc107/soundClaudio -- --recurse-submodules
```

* `cd ~` moves into your **home folder** (the one with your name). This is a good place: **avoid Desktop, Documents and Downloads**, which iCloud may sync and offload, and the background service needs the files to stay put.
* `gh repo clone mrc107/soundClaudio` downloads the hub into a new folder `~/soundClaudio`.
* `--` passes the rest to git; `--recurse-submodules` also downloads the three apps (labClaudio, trackClaudio, crateClaudio) into their folders.

Check: `ls ~/soundClaudio` should list `labClaudio`, `trackClaudio`, `crateClaudio`, `site` and others. If the `labClaudio` folder is empty, run:

```sh
cd ~/soundClaudio && git submodule update --init
```

(`git submodule update --init` downloads apps that were skipped.)

### 4.6 Install labClaudio

```sh
cd ~/soundClaudio/labClaudio
./setup.sh
```

* `cd` moves into the labClaudio folder; `./setup.sh` runs its setup script in **preview mode**: it lists what it would do and **changes nothing**. Lines starting with `MISSING:` tell you what to install first.

If the preview looks right, run it for real, and also install the background service:

```sh
./setup.sh --apply --service
```

* `--apply` really does the work: creates the two Python environments (in `~/Library/Application Support/soundClaudio/labClaudio/venvs`), builds the label image in Docker, and copies the settings file `labclaudio.toml`.
* `--service` also installs the background service (a "LaunchAgent") that starts labClaudio every time you log in.
* It is **safe to run again**: finished steps are recognised and skipped.

**Prefer questions and answers?** Instead of `setup.sh`, you can run the guided installer, which explains each step and asks before changing anything (it also does the Discogs login of step 4.7):

```sh
python3 installer/setup_wizard.py --dry-run   # only shows the plan
python3 installer/setup_wizard.py             # does it, asking first
```

### 4.7 Connect your Discogs account

Run the guided installer. Steps you already did in 4.6 are recognised and skipped, so it goes straight to the Discogs login:

```sh
python3 installer/setup_wizard.py
```

* `python3` is the Python that came with the Command Line Tools (step 4.1); `installer/setup_wizard.py` is the guided installer.
* It opens <https://www.discogs.com/settings/developers>: press **Generate new token**, copy it, and paste it into Terminal when asked. **Nothing appears while you paste**: that is normal, press Return.
* It checks the token with Discogs straight away ("Logged in as …"), saves it in `~/.config/soundClaudio/labClaudio/discogs.yaml` (a file only you can read), and writes your Discogs user name into the settings file `labclaudio.toml`.
* It warns you if your collection has no **BPM** field (section 1).
* It asks the label size: choose **89x36** unless you were told otherwise.

Every other setting is optional. To see or change them, open the settings file in TextEdit:

```sh
open -e labclaudio.toml
```

(`open -e` opens a file in TextEdit. `labclaudio.example.toml` explains each setting.) After changing settings, restart the service:

```sh
launchctl kickstart -k gui/$(id -u)/local.soundclaudio.labclaudio
```

* `launchctl` controls background services; `kickstart -k` restarts one (`-k` stops it first if it is running); `gui/$(id -u)/local.soundclaudio.labclaudio` is the labClaudio service in your login session.

---

## 5. Check that it works

1. Open <http://127.0.0.1:8766/> in your browser. You should see **New arrivals**, **Collection** and **Shelves**.
2. Run the built-in health check (Way B):

```sh
cd ~/soundClaudio/labClaudio && ./doctor.py
```

   * `doctor.py` only **reads** and reports: Docker, Discogs token, Rekordbox, microphone, printer, service. Every line should start with ✓. Anything else comes with a hint.

3. Try one release: on **New arrivals**, paste a Discogs release number (the digits at the end of a Discogs release link) and press **Make labels**. If BPMs are missing, tap along to the record (Tap button or space bar), or type them. The labels open as PDFs in Preview.

---

## 6. Update, repair, uninstall

**Update**
* Way A: download the newest installer from the Releases page, open it and press **Update / repair**. Your records, shelf plan and settings are kept; every replaced program file gets a `.bak_<time>` copy.
* Way B:

```sh
cd ~/soundClaudio && git pull --recurse-submodules && cd labClaudio && ./setup.sh --apply --service
```

  * `git pull --recurse-submodules` downloads the newest hub and apps; `./setup.sh --apply --service` updates the environments if needed (skips what is already up to date).

**Uninstall** (your Discogs data is never touched; only this Mac's copy goes)
1. Stop and remove the background service:

```sh
launchctl bootout gui/$(id -u)/local.soundclaudio.labclaudio; mv ~/Library/LaunchAgents/local.soundclaudio.labclaudio.plist ~/.Trash/
```

   * `launchctl bootout` stops the service now; `mv … ~/.Trash/` moves its settings file to the Trash (you can still put it back).
2. In Finder, move the folder (`labClaudio` for Way A, `soundClaudio` for Way B) to the Trash. **Your records files and shelf plan are inside**: copy them somewhere first if you want to keep them.
3. Optional (Way B): `~/Library/Application Support/soundClaudio/labClaudio` holds the Python environments; move it to the Trash too.

---

## 7. Problems and fixes

| What you see | What it means | Fix |
|---|---|---|
| `zsh: command not found: brew` | Homebrew is installed but Terminal cannot find it (Apple Silicon) | Run the *Next steps* commands Homebrew printed at the end of step 4.2, then open a new Terminal window |
| `xcrun: error: invalid active developer path` | The Command Line Tools are missing (often after a macOS update) | Run `xcode-select --install` again |
| `Repository not found` or `404` | Your GitHub account has no access yet, or you are logged in with another account | Accept Marco's invitation e-mail; check with `gh auth status` |
| *"cannot be opened because it is from an unidentified developer"* | macOS blocks unsigned apps the first time | See step 3.4 (right-click > Open, or Open Anyway) |
| `Cannot connect to the Docker daemon` / "Docker is not running" | Colima is stopped (for example after a restart) | `colima start` |
| <http://127.0.0.1:8766/> does not load | The service is not running | `launchctl kickstart -k gui/$(id -u)/local.soundclaudio.labclaudio`, then `./doctor.py` for details |
| "Not found on Discogs" for a release | Wrong number, or Discogs did not answer | Check the number in the release link; try again in a minute |
| "Resource temporarily unavailable" (Errno 11) | The folder is in iCloud and macOS offloaded files | Keep the install in your home folder, not Desktop or Documents with iCloud sync |

Still stuck: run `./doctor.py` in `labClaudio` and send its output to Marco. It contains no passwords or tokens.

---

## 8. Words used in this guide

* **Terminal**: the Mac app where you type commands instead of clicking.
* **Command**: one line you paste into Terminal and run with Return.
* **Home folder** (`~`): the folder with your name, which holds Desktop, Documents and Downloads.
* **git**: the tool that downloads code and keeps track of its versions.
* **Repository (repo)**: one project's code on GitHub. soundClaudio is a repo that contains three other repos (**submodules**).
* **Homebrew** (`brew`): installs command-line tools on macOS.
* **Token**: a long password-like code that lets an app use your Discogs account. Keep it private.
* **Background service** (LaunchAgent): a program macOS starts by itself when you log in; here, labClaudio.
* **127.0.0.1:8766**: an address that only works on your own Mac: labClaudio's page.
* **Docker / Colima**: run a small Linux computer inside your Mac; the label generator needs it for its fonts.

---

## 9. For maintainers

The hub for Marco's record-shop tools. The hub holds the djAdmin website and its Cloudflare worker, and it links the three apps as git submodules.

### What is where

| Folder | What it is |
|---|---|
| `trackClaudio/` | djAdmin tracker (Apps Script backend, orders, arrivals, totals) |
| `labClaudio/` | labels app (local service on this Mac, 127.0.0.1:8766) |
| `crateClaudio/` | shelving (coming soon) |
| `site/`, `worker/`, `wrangler.jsonc` | the website (worker name `djadmin`), with its history carried over from trackClaudio |

`site/hub.html` is a start page that links to all of the above. Each app has its own README: [labClaudio](labClaudio/README.md), [trackClaudio](trackClaudio/README.md), [crateClaudio](crateClaudio/README.md).

Extra requirements for maintenance: **Node.js 20 or newer** (`brew install node`) for the website tests and deploys, access to the Cloudflare account (worker `djadmin`, deployed with `npx wrangler deploy` from this folder), and for trackClaudio the Apps Script tool `clasp` (see [trackClaudio/README.md](trackClaudio/README.md)).

### Repositories

| Repo | Visibility | What |
|---|---|---|
| [mrc107/soundClaudio](https://github.com/mrc107/soundClaudio) | private | this hub: website, worker, submodule pointers |
| [mrc107/labclaudio](https://github.com/mrc107/labclaudio) | **public** | labClaudio installer and releases (generated from labClaudio-dev by `installer/export_public.py`); the one most people need |
| mrc107/labClaudio-dev | private | labClaudio development repo (the `labClaudio/` submodule; renamed from mrc107/labClaudio, earlier djadmin-labels) |
| mrc107/labClaudio-archive | private | labClaudio history archive |
| mrc107/trackClaudio | private | the tracker backend (renamed from djAdmin) |
| mrc107/crateClaudio | private | shelving (README only for now) |

Names are always spelled with a C: soundClaudio, labClaudio, trackClaudio, crateClaudio. The public repo name is lower case (`labclaudio`).

### Older documents

Finished plans move to [`docs/archive/`](docs/archive/) with a note on top. So far: [`PLAN-autonomous.md`](docs/archive/PLAN-autonomous.md) (the 2026-12-18 reorganisation plan, carried out).

### Clone

```sh
git clone --recurse-submodules https://github.com/mrc107/soundClaudio.git
```

If you cloned without that flag, run `git submodule update --init` to fetch the sub-repos.

### How to bump a submodule

Each child is its own repo. The hub only records which commit of each child to use.

1. Work and commit inside the child, for example `cd labClaudio && git commit ... && git push`.
2. In the hub, record the new commit: `git add labClaudio && git commit -m "bump labClaudio"`.

### Tests

```sh
node --test tests
```

`tests/worker.test.js` covers the login gate of the worker; `tests/inbox.test.js` covers the Inbox page's keyboard and accessibility rules (helpers in `site/inbox-keys.js`).

### Deploy the website

```sh
npx wrangler deploy
```

Run it from this folder, with only committed changes in `site/` and `worker/`. Roll back with `npx wrangler rollback <version-id>` (`npx wrangler deployments list` shows the ids).

## Licence

The hub code (`site/`, `worker/`, `tests/`) is under the MIT licence: see [LICENSE](LICENSE). The submodules are separate repos: see each repo for its own licence.
