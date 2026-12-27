# aws-drawio-topology

An AWS solutions-architect skill that draws. It turns a requirement, IaC (Terraform, CloudFormation, CDK) or a described environment into a **native, editable draw.io file** (`.drawio`) that uses the **current official AWS Architecture Icons**: category-colored 48 px service icons, labels under icons, and the current group containers (AWS Cloud > Region > VPC > Availability Zone > Subnet).

| What it does | Example request |
|---|---|
| **Draw a new topology** from a requirement, a design doc or a SoW section | *"Buat diagram topologi AWS: CloudFront + WAF, ALB, ECS Fargate di 2 AZ, Aurora PostgreSQL Multi-AZ, region Jakarta"* |
| **Draw from IaC** (Terraform, CloudFormation, CDK) so the diagram matches what is deployed | *"Generate the AWS diagram from the Terraform in ./infra"* |
| **Network and multi-account** views: VPCs, subnets with CIDRs, Transit Gateway, Network Firewall, VPN, landing zone | *"Draw the hub-and-spoke network: Network account with TGW and inspection VPC, Prod and Dev spokes, 2 site-to-site VPNs"* |
| **Update or redo** an existing `.drawio` and re-validate it | *"Add an SQS queue and a worker Lambda behind EventBridge to diagram.drawio"* |

Every diagram is checked by `scripts/validate.py` before it is delivered (valid XML, correct group nesting, known current icons only, no legacy 2019 icons, no lines through icons), and rendered to PNG for a visual check when the draw.io desktop app is installed.

The skill only draws what you give it. It does not review the architecture against the AWS Well-Architected Framework (Multi-AZ, encryption, backup, least privilege). Review the design first, for example with an `aws-well-architected-review` skill, then draw it with this one.

The folder follows the open [Agent Skills](https://agentskills.io/) format (`SKILL.md` + `references/`, `scripts/`, `examples/`), so the same folder works in Claude, Kiro, Codex and ChatGPT, on macOS, Linux and Windows.

![Example output: serverless order API](examples/aws-serverless-event-driven.png)

**Contents of this README:** [Folder contents](#folder-contents) · [Prerequisites by operating system](#prerequisites-by-operating-system) · [Get the skill](#get-the-skill) · [Install and use per platform](#install-and-use-per-platform) · [Example use cases, step by step](#example-use-cases-step-by-step) · [Expected output](#expected-output) · [Keeping the AWS icons current](#keeping-the-aws-icons-current) · [Troubleshooting](#troubleshooting) · [Updates and versioning](#updates-and-versioning)

## Folder contents

| Path | Contents |
|---|---|
| `SKILL.md` | Main instructions: workflow, design rules for the current AWS look, connector rules, XML skeleton, layout recipe, quality bar |
| `scripts/aws_icon.py` | Looks up the exact draw.io style for any AWS service or resource (1175 shapes). Legacy 2019 icons and retired icons are flagged and ranked last |
| `scripts/validate.py` | Structural and AWS-library validation of a `.drawio` file. Exit code 1 on errors, so it can gate delivery |
| `scripts/refresh_catalog.py` | Rebuilds the icon catalog from draw.io's AWS library on GitHub (see [Keeping the AWS icons current](#keeping-the-aws-icons-current)) |
| `references/aws-groups.md` | Copy-ready styles for AWS Cloud, Region, AZ, VPC, public/private subnet, security group, Auto Scaling group, account, on-premises and generic groups, plus the category colors |
| `references/aws-catalog.json` | Icon catalog behind the scripts (draw.io AWS4 library). The agent queries it through `aws_icon.py`, it never reads it whole |
| `examples/aws-3tier-multi-az.drawio` | Reference network diagram: CloudFront > ALB > EC2 > Aurora across 2 AZs |
| `examples/aws-serverless-event-driven.drawio`, `.png` | Reference serverless diagram: CloudFront + WAF, API Gateway + Cognito, Lambda, DynamoDB, EventBridge > SQS > Lambda > SNS |

Total size is about 1 MB, well under the upload limits of claude.ai and ChatGPT, so the same zip works for every platform.

## Prerequisites by operating system

| Need | Why | Required? |
|---|---|---|
| Python 3 (standard library only, no `pip install`) | `aws_icon.py`, `validate.py`, `refresh_catalog.py` | Yes |
| draw.io desktop app | Renders the diagram to PNG so the agent can look at it and fix clipped labels or crossed lines | Recommended. Without it the diagram is still validated, the agent says it was not rendered, and you open it at [app.diagrams.net](https://app.diagrams.net/) |

Shell blocks marked `bash` are for macOS and Linux (Terminal); blocks marked `powershell` are for Windows (Windows Terminal or PowerShell).

### macOS

```bash
brew install git python
brew install --cask drawio
```

The cask adds the `drawio` command to your `PATH`. Without Homebrew, download the `.dmg` from [draw.io desktop releases](https://github.com/jgraph/drawio-desktop/releases); the command is then `/Applications/draw.io.app/Contents/MacOS/draw.io`.

### Linux

```bash
sudo apt update
sudo apt install -y git python3 xvfb
```

Then install draw.io desktop: download the `.deb` (Debian/Ubuntu) or `.rpm` (Fedora) from [draw.io desktop releases](https://github.com/jgraph/drawio-desktop/releases) and install it (`sudo apt install ./drawio-amd64-*.deb`), or `sudo snap install drawio`. On a server without a display, exports need a virtual display: `xvfb-run -a drawio -x -f png ...`.

### Windows 10 and 11

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.12 -e
winget install --id JGraph.Draw -e
```

The draw.io command is `"C:\Program Files\draw.io\draw.io.exe"`. On Windows the Python command is `py` (or `python`), not `python3`; if an agent keeps calling `python3` and fails, tell it to use `py`.

### Check the setup

macOS and Linux:

```bash
python3 --version
drawio --version
```

Windows:

```powershell
py --version
& "C:\Program Files\draw.io\draw.io.exe" --version
```

### Run the scripts yourself

Find an icon style, validate a diagram, and render it:

```bash
cd ~/ps-ai-hub/skill/aws-drawio-topology
python3 scripts/aws_icon.py transit gateway
python3 scripts/validate.py examples/aws-serverless-event-driven.drawio
drawio -x -f png -s 2 -b 20 -o out.png examples/aws-serverless-event-driven.drawio
```

```powershell
cd "$HOME\ps-ai-hub\skill\aws-drawio-topology"
py scripts\aws_icon.py transit gateway
py scripts\validate.py examples\aws-serverless-event-driven.drawio
& "C:\Program Files\draw.io\draw.io.exe" -x -f png -s 2 -b 20 -o out.png examples\aws-serverless-event-driven.drawio
```

`validate.py` reports ERRORS and WARNINGS. ERRORS (malformed XML, duplicate ids, broken parent or edge references, unknown or legacy AWS icons, old AWS shape libraries, XML comments) make the exit code 1. WARNINGS (overlapping shapes, lines that pass through an icon, hand-made waypoints, non-orthogonal edges, retired icons) are only reported, and the agent reviews each one.

---

## Get the skill

The repo is private. Sign in when Git asks (Git Credential Manager on Windows), or run `gh auth login` first if you use the GitHub CLI.

```bash
git clone https://github.com/ics-compute/ps-ai-hub.git ~/ps-ai-hub
```

```powershell
git clone https://github.com/ics-compute/ps-ai-hub.git "$HOME\ps-ai-hub"
```

Already cloned? Update with `git -C ~/ps-ai-hub pull`. With a symlink or junction install that is all you need; with a copy install, repeat the copy after `git pull`.

### Build the upload zip (claude.ai and ChatGPT)

macOS and Linux:

```bash
cd ~/ps-ai-hub/skill
zip -r aws-drawio-topology.zip aws-drawio-topology -x '*.DS_Store' '*/__pycache__/*'
```

Windows (`tar.exe` is built into Windows 10 1803 and later):

```powershell
cd "$HOME\ps-ai-hub\skill"
tar.exe -a -c -f aws-drawio-topology.zip aws-drawio-topology
```

Both produce `aws-drawio-topology.zip` (about 400 KB) with the `aws-drawio-topology` folder inside. The same zip can be extracted into a Kiro or Codex skills folder. If an uploader wants `SKILL.md` at the zip root instead:

```bash
cd ~/ps-ai-hub/skill/aws-drawio-topology
zip -r ../aws-drawio-topology.zip . -x '*.DS_Store' '*/__pycache__/*'
```

```powershell
cd "$HOME\ps-ai-hub\skill"
tar.exe -a -c -f aws-drawio-topology.zip -C aws-drawio-topology SKILL.md README.md examples references scripts
```

---

## Install and use per platform

The folder name must stay `aws-drawio-topology` (it matches `name` in `SKILL.md`), with `SKILL.md` directly inside it. Install per user (personal folder) rather than inside a project repo, so a `git pull` of `ps-ai-hub` does not show up as changes in your project.

| Platform | Personal skills folder (macOS/Linux) | Personal skills folder (Windows) | Project skills folder |
|---|---|---|---|
| Claude Code | `~/.claude/skills/` | `%USERPROFILE%\.claude\skills\` | `.claude/skills/` |
| Kiro | `~/.kiro/skills/` | `%USERPROFILE%\.kiro\skills\` | `.kiro/skills/` |
| Codex | `~/.agents/skills/` | `%USERPROFILE%\.agents\skills\` | `.agents/skills/` |

### 1. Claude Code

**Install for all projects (personal).** A symlink (macOS/Linux) or junction (Windows, no admin rights needed) keeps the skill in step with `git pull`:

```bash
mkdir -p ~/.claude/skills
ln -sfn ~/ps-ai-hub/skill/aws-drawio-topology ~/.claude/skills/aws-drawio-topology
```

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.claude\skills\aws-drawio-topology" -Target "$HOME\ps-ai-hub\skill\aws-drawio-topology" | Out-Null
```

If you already have a copy in `~/.claude/skills/aws-drawio-topology`, move it away first (`mv ~/.claude/skills/aws-drawio-topology ~/aws-drawio-topology.old`) so the link can take its place.

**Or for a single project** (can be committed so the whole team gets the same skill). Run in the project folder:

```bash
mkdir -p .claude/skills
cp -R ~/ps-ai-hub/skill/aws-drawio-topology .claude/skills/
```

```powershell
New-Item -ItemType Directory -Force .claude\skills | Out-Null
Copy-Item "$HOME\ps-ai-hub\skill\aws-drawio-topology" -Destination .claude\skills\ -Recurse -Force
```

**Usage:**

- Automatic: ask for an AWS diagram or topology ("buat diagram topologi AWS ...", "draw the architecture for ..."). Claude loads the skill because the request matches its `description`.
- Manual: type `/aws-drawio-topology` followed by your request, for example:

  ```text
  /aws-drawio-topology Draw a 3-tier web app in ap-southeast-3: Route 53, CloudFront + WAF, ALB, EC2 Auto Scaling in 2 AZs, Aurora PostgreSQL Multi-AZ, S3 for static assets. Save it as webapp.drawio.
  ```

- Check that the skill is loaded: ask *"Which draw.io style should I use for an Amazon VPC group?"*. The answer should cite `grIcon=mxgraph.aws4.group_vpc2` from `references/aws-groups.md`.

**claude.ai (web and desktop app):** build the zip ([above](#build-the-upload-zip-claudeai-and-chatgpt)) and upload it from the Skills menu in claude.ai Settings (the menu location can change between versions). claude.ai has no draw.io app, so the diagram is validated but not rendered; open the `.drawio` at [app.diagrams.net](https://app.diagrams.net/) to look at it.

### 2. Kiro (IDE and CLI)

**Kiro IDE, via the UI (all operating systems):**

1. Open the Kiro panel > **Agent Steering & Skills** section.
2. Click **+** > **Import a skill** > **Local folder**.
3. Select the folder `ps-ai-hub/skill/aws-drawio-topology` in your home folder.

The **GitHub** option in the import dialog only works for public repos. Since `ps-ai-hub` is internal, use **Local folder**.

**Kiro CLI or manual:**

```bash
# global (all workspaces)
mkdir -p ~/.kiro/skills
cp -R ~/ps-ai-hub/skill/aws-drawio-topology ~/.kiro/skills/

# or workspace (can be committed to the project repo)
mkdir -p .kiro/skills
cp -R ~/ps-ai-hub/skill/aws-drawio-topology .kiro/skills/
```

```powershell
# global (all workspaces)
New-Item -ItemType Directory -Force "$HOME\.kiro\skills" | Out-Null
Copy-Item "$HOME\ps-ai-hub\skill\aws-drawio-topology" -Destination "$HOME\.kiro\skills\" -Recurse -Force

# or workspace (can be committed to the project repo)
New-Item -ItemType Directory -Force .kiro\skills | Out-Null
Copy-Item "$HOME\ps-ai-hub\skill\aws-drawio-topology" -Destination .kiro\skills\ -Recurse -Force
```

**Usage:**

- Automatic through `description` matching, or type `/aws-drawio-topology` in chat (IDE or `kiro-cli chat`).
- **Custom agents** do not load skills by default. Add the skill to `resources` in the agent file (`~/.kiro/agents/<name>.json`):

  ```json
  "resources": [
    "skill://~/.kiro/skills/aws-drawio-topology/SKILL.md"
  ]
  ```

- Kiro Web only reads workspace skills (`.kiro/skills/` in the repo), not the personal folder.

### 3. OpenAI Codex (CLI, IDE extension, ChatGPT desktop app)

Codex reads skills from the personal folder and from `.agents/skills/` between the working folder and the repo root. Symlinks are supported.

```bash
# personal (all repos)
mkdir -p ~/.agents/skills
ln -sfn ~/ps-ai-hub/skill/aws-drawio-topology ~/.agents/skills/aws-drawio-topology

# or repo (at the project repo root)
mkdir -p .agents/skills
cp -R ~/ps-ai-hub/skill/aws-drawio-topology .agents/skills/
```

```powershell
# personal (all repos)
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
New-Item -ItemType Junction -Path "$HOME\.agents\skills\aws-drawio-topology" -Target "$HOME\ps-ai-hub\skill\aws-drawio-topology" | Out-Null

# or repo (at the project repo root)
New-Item -ItemType Directory -Force .agents\skills | Out-Null
Copy-Item "$HOME\ps-ai-hub\skill\aws-drawio-topology" -Destination .agents\skills\ -Recurse -Force
```

**Usage:**

- Type `$aws-drawio-topology` in the prompt, or run `/skills` and pick the skill. Codex can also pick it on its own when the task matches its `description`.
- Make sure the Codex sandbox allows running `python3` and `drawio`, since validation and rendering use both. `refresh_catalog.py` (without `--src`) also needs network access to GitHub.
- If the skill does not show up, restart Codex.

### 4. ChatGPT (web)

The **Skills** feature in ChatGPT is available on Business, Enterprise, Healthcare and Edu plans and depends on workspace settings. A workspace admin needs to turn on *Enable skills* and *Enable skill uploading* under Permissions & roles.

**Upload the skill:**

1. Build the zip ([above](#build-the-upload-zip-claudeai-and-chatgpt)).
2. In ChatGPT: sidebar **Plugins** > **Skills** tab > **Create** > **Upload from your computer** > select the zip. If the upload rejects the zip structure, use the variant with `SKILL.md` at the zip root.
3. Wait for the scan to finish. If the status is **Needs Review**, read the details and approve.
4. Share with the team: **•••** menu on the skill > **Share** > choose people, groups, or the workspace.

**Usage:** ChatGPT uses the skill automatically when relevant. To be sure, name the skill in the prompt and attach the inputs (requirement, IaC files, existing `.drawio`).

Things to watch for in ChatGPT:

- The scripts need only Python's standard library, so they run in the ChatGPT execution environment.
- There is no draw.io app there, so the agent can validate but not render. Download the `.drawio` and open it at [app.diagrams.net](https://app.diagrams.net/) or in draw.io desktop to review it.

**Plans or workspaces without Skills** (for example personal accounts): use a **Project** instead.

1. Create a new Project, for example "AWS Topology".
2. Upload as project files: `SKILL.md`, `references/aws-groups.md`, `scripts/aws_icon.py`, `scripts/validate.py`, `references/aws-catalog.json` and one example `.drawio`.
3. Set the project instructions to:

   > For any AWS architecture or topology diagram, read and follow the SKILL.md file in this project. Look up every icon style with aws_icon.py, never invent a shape name, and run validate.py on the .drawio before delivering it.

This only imitates a skill: ChatGPT does not load files progressively like a real skill, so results may be less consistent.

---

## Example use cases, step by step

The examples use Claude Code slash commands. Kiro uses the same commands, Codex uses `$` instead of `/` (`$aws-drawio-topology`), and in ChatGPT attach the files and start with *"Use the aws-drawio-topology skill to ..."*. Customer names, CIDRs and project IDs below are examples.

### Case 1: Diagram from a requirement

You need: the workload description (tiers, services, Region, how many AZs), and any CIDRs or names you want on the diagram.

1. Make a working folder and start the agent there.

   ```bash
   mkdir -p ~/work/PRJ-0042/diagram && cd ~/work/PRJ-0042/diagram && claude
   ```

   ```powershell
   New-Item -ItemType Directory -Force "$HOME\work\PRJ-0042\diagram" | Out-Null; cd "$HOME\work\PRJ-0042\diagram"; claude
   ```

2. Ask:

   ```text
   /aws-drawio-topology Draw the architecture for PT Contoh Tbk in ap-southeast-3: Route 53, CloudFront + WAF, ALB in public subnets, ECS Fargate in private subnets across 2 AZs, Aurora PostgreSQL Multi-AZ, ElastiCache Redis, S3 for uploads, NAT gateway per AZ. VPC 10.20.0.0/16. Save as webapp.drawio.
   ```

3. The agent states its assumptions in one line (it asks at most one question, only when the scope is truly unclear), looks up every icon with `aws_icon.py`, writes `webapp.drawio`, runs `validate.py` until it reports 0 errors, renders `webapp.png` and fixes what it sees (clipped labels, crossed lines, crowded groups).
4. Open `webapp.drawio` in draw.io desktop or at app.diagrams.net and adjust if needed. Every shape is a real draw.io AWS shape, so it stays editable.

### Case 2: Diagram from Terraform (or CloudFormation, CDK)

You need: the IaC folder.

1. Start the agent in the repo root.
2. Ask:

   ```text
   /aws-drawio-topology Generate the topology from the Terraform in ./infra. One page for the network (VPCs, subnets with CIDRs, route targets), one page for the application flow. Save as docs/architecture.drawio.
   ```

3. The agent lists the resources from the code rather than guessing, draws only what is defined there, and leaves out values that are not in the code (for example a CIDR that comes from a variable without a default) instead of inventing them. It says which values it could not resolve.

### Case 3: Multi-account network with Transit Gateway and Network Firewall

1. Ask:

   ```text
   /aws-drawio-topology Draw a centralized inspection network: Network account with Transit Gateway shared through RAM, inspection VPC with AWS Network Firewall in 2 AZs, egress VPC with NAT gateways; Prod and Dev spoke accounts with app and data subnets; 2 site-to-site VPNs to the head office. Show the TGW route tables. Save as network.drawio.
   ```

2. The agent draws one AWS Account group per account, keeps the strict nesting (Account > Region > VPC > AZ > Subnet), routes spokes through the Transit Gateway hub instead of drawing every pair, and adds a legend for solid versus dashed lines.
3. Real account IDs and public IPs appear only if you gave them; otherwise the groups say "Production account" and similar.

### Case 4: Update an existing diagram

1. Put the `.drawio` in the working folder and ask:

   ```text
   /aws-drawio-topology In network.drawio, add a third spoke account "Shared Services" with a VPC 10.30.0.0/22 attached to the Transit Gateway. Keep the existing layout.
   ```

2. The agent edits the file in place, re-runs `validate.py` and the render, and reports what changed.

### Case 5: Check a diagram someone else made

```bash
python3 ~/ps-ai-hub/skill/aws-drawio-topology/scripts/validate.py their-diagram.drawio
```

Or ask the agent: *"/aws-drawio-topology Review their-diagram.drawio: legacy icons, wrong nesting, lines through icons. Fix it in a copy."* Diagrams made with the old 2017 to 2019 AWS icons (white squares with outlines) fail validation, and the agent swaps them for the current icons.

## Expected output

Every run must end with:

- the path to the `.drawio` file (plus the `.png` when draw.io desktop is installed),
- the `validate.py` result: 0 errors, and any warning that remains with the reason it is acceptable,
- a short summary of what is drawn (accounts, Regions, VPCs, main flows),
- the assumptions made, and anything left out because it was not provided (CIDRs, account IDs, names),
- a note when the diagram was validated but not rendered (no draw.io app).

If any of these is missing, ask the agent to complete it before the diagram goes into a customer document.

## Keeping the AWS icons current

The icons come from draw.io's built-in AWS library (`mxgraph.aws4`), which follows the official AWS Architecture Icons releases. `references/aws-catalog.json` is a snapshot of that library. When AWS publishes a new icon set, or `aws_icon.py` cannot find a newer service, refresh the catalog:

```bash
cd ~/ps-ai-hub/skill/aws-drawio-topology
python3 scripts/refresh_catalog.py --dry-run
python3 scripts/refresh_catalog.py
```

```powershell
cd "$HOME\ps-ai-hub\skill\aws-drawio-topology"
py scripts\refresh_catalog.py --dry-run
py scripts\refresh_catalog.py
```

- `--dry-run` prints how many entries were found and every icon that would be added, removed or changed, without writing anything.
- The script downloads `Sidebar-AWS4.js` (current icons) and `Sidebar-AWS4b.js` (2019 legacy icons) from the [draw.io repo](https://github.com/jgraph/drawio) and reads them as text; it never runs them. Offline, put both files in a folder and pass `--src <folder>`.
- If the draw.io source format changes and the parse finds too few icons, the script stops and does not overwrite the catalog.
- Icons that draw.io moved to its *Retired* palette (for example QuickSight, WorkSpaces Family, Migration Hub, OpsWorks) are flagged `retired`: `aws_icon.py` lists them last with a RETIRED note, and `validate.py` warns when a diagram uses one.
- After a refresh, run `validate.py` on the examples, then commit the new `aws-catalog.json` in a pull request so the whole team gets it with `git pull`.

The draw.io library can lag behind an AWS icon release. A brand-new service may have no icon yet; the agent then uses the closest category icon and says so.

## Troubleshooting

| Symptom | Fix |
|---|---|
| `python3: command not found` on Windows | Use `py` (Python launcher). Tell the agent to use `py` if it keeps calling `python3`. |
| The agent says the diagram was validated but not rendered | draw.io desktop is not installed or not on `PATH`. Install it (see the prerequisites) and restart the agent, or open the `.drawio` at app.diagrams.net. |
| `drawio` export hangs or fails on a Linux server | No display. Run it through `xvfb-run -a drawio -x -f png ...`. |
| `no match for: ...` from `aws_icon.py` | Try a shorter or different keyword (`sqs` instead of `simple queue service`, `transit gateway` instead of `tgw`). If the service is new, run `refresh_catalog.py`. |
| `resIcon ... unknown or legacy` from `validate.py` | The diagram uses an invented or 2019-style icon. Replace it with the style `aws_icon.py` returns. |
| `straight line ... passes through ...` warning | Move one of the nodes to another row or column, or route the flow through a hub node (ALB, API Gateway, Transit Gateway, EventBridge). |
| The skill does not appear | The folder must be named `aws-drawio-topology` with `SKILL.md` directly inside. Restart the agent. On Windows, if the junction is not picked up, use the `Copy-Item` install instead. |
| `git clone` asks for a password or fails | The repo is private: sign in through Git Credential Manager or run `gh auth login`, and make sure your account is in the `ics-compute` organization. |

## Updates and versioning

- The version is in `SKILL.md` (`metadata.version`). Current: 1.2 (November 2026): Agent Skills metadata, portable paths, the serverless example, `refresh_catalog.py` and retired-icon flags.
- Design rules come from the draw.io AWS diagram guide (https://www.drawio.com/docs/diagram-types/aws-diagrams/) and draw.io's diagram generation reference (https://www.drawio.com/docs/reference/diagram-generation/), distilled into `SKILL.md`.
- Icon catalog source: draw.io `Sidebar-AWS4.js` and `Sidebar-AWS4b.js`; refresh it with `scripts/refresh_catalog.py`.
- Symlinked installs update with `git pull` in `ps-ai-hub`; copied installs and uploaded zips need the copy or upload repeated.
