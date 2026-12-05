# Exercise 1: MCP servers and coding agents

In this exercise, you'll set up a development environment, connect a coding agent to a popular public MCP server, and then, as a bonus, try an MCP server that requires authentication.

- [Step 1: Set up your development environment](#step-1-set-up-your-development-environment)
- [Step 2: Set up a coding agent](#step-2-set-up-a-coding-agent)
- [Step 3: Use a public MCP server (no auth)](#step-3-use-a-public-mcp-server-no-auth)
- [Bonus: Use an authenticated MCP server](#bonus-use-an-authenticated-mcp-server)

---

## Step 1: Set up your development environment

Pick **one** of the options below to get the workshop repository open and ready.

### Option A: GitHub Codespaces (recommended)

Everything is pre-configured — no local installs needed. You just need a [GitHub account](https://github.com/). Codespaces includes VS Code with GitHub Copilot, and you can use the [Copilot Free plan](https://docs.github.com/en/copilot/concepts/billing/individual-plans) if you don't have another Copilot plan.

1. Login to your GitHub account.
2. Go to [github.com/pamelafox/python-mcp-workshop](https://github.com/pamelafox/python-mcp-workshop).
3. Select the green **Code** button, switch to the **Cloud** tab, and then select **Create codespace on main** in the **Codespaces** section.

   <img src="docs/screenshot_codespaces_open.png" alt="Screenshot of the Code menu with the Cloud tab selected and the Create codespace on main button" width="350">

4. Wait for the Codespace to build. Once the editor loads, you're ready to move on to [Step 2](#step-2-set-up-a-coding-agent).

### Option B: VS Code + Dev Containers

This runs the same pre-configured environment locally inside a Docker container.

**Prerequisites:**

- [VS Code](https://code.visualstudio.com/) installed
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) installed in VS Code

**Steps:**

1. Clone the repository:

   ```bash
   git clone https://github.com/pamelafox/python-mcp-workshop.git
   ```

2. Open the folder in VS Code:

   ```bash
   code python-mcp-workshop
   ```

3. When prompted "Reopen in Container", click **Reopen in Container**. (Or open the Command Palette and run **Dev Containers: Reopen in Container**.)
4. Wait for the container to build. Once the editor reloads, you're ready to move on to [Step 2](#step-2-set-up-a-coding-agent).

### Option C: Local environment

If you prefer to work without Docker or Codespaces, you can set up a local Python environment.

**Prerequisites:**

- [uv](https://docs.astral.sh/uv/getting-started/installation/) (recommended): Python package manager that can also download Python if you don't yet have it installed. Alternatively, you can use Python 3.11 or later with `pip`.
- [Node.js](https://nodejs.org/) 20 or later (optional): Needed to run `npx` for the MCP developer tools in Exercise 2.

**Steps:**

1. Clone (or download) the repository:

   ```bash
   git clone https://github.com/pamelafox/python-mcp-workshop.git
   cd python-mcp-workshop
   ```

2. Install dependencies:

   ```bash
   uv sync
   ```

   If you're not using uv, create a virtual environment and install the packages with pip instead:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   python -m pip install "fastmcp[apps]>=4.2"
   ```

   Then throughout the workshop, drop `uv run` from commands. For example, run `python servers/store_server.py` instead of `uv run servers/store_server.py`, and `fastmcp run ...` instead of `uv run fastmcp run ...`.

3. Open the folder in your editor of choice (VS Code, PyCharm, etc.). Once the editor loads, you're ready to move on to [Step 2](#step-2-set-up-a-coding-agent).

---

## Step 2: Set up a coding agent

Set up **one** of the coding agents from the instructions below: [GitHub Copilot in VS Code / Codespaces](#option-a-github-copilot-in-vs-code--codespaces), [GitHub Copilot CLI](#option-b-github-copilot-cli), [Claude Code](#option-c-claude-code), or [Codex CLI](#option-d-codex-cli). If you're using Codespaces, the first option requires no installation.

You are welcome to use another MCP-compatible coding agent, like [Goose](https://block.github.io/goose/) or [Pi](https://pi.dev/), but agents vary in how fully they support MCP features, so you may encounter issues. The exercises show commands for the four agents above; for other agents, consult their documentation for adding MCP servers and skills.

### Option A: GitHub Copilot in VS Code / Codespaces

1. Check the right side of VS Code to see if the Copilot Chat side panel is already open. If it's not open, find the "Toggle Chat" icon at the top of VS Code, locate and click it to open the side panel.

   ![Screenshot of "Toggle chat" icon in top right](docs/screenshot_copilot_togglechat.png)

   > 🪧 **Note:** If this is your first time using GitHub Copilot, you will need to accept the usage terms to continue.

2. Make sure the chat is in **Agent** mode. (You may not see "Agent", but you should see a loop icon which says "Agent" upon clicking.)

   ![Screenshot of chat box with "Agent" mode selected](docs/screenshot_copilot_agent.png)

3. Send a test message "Hello" to confirm the agent is working.
4. Move on to [Step 3](#step-3-use-a-public-mcp-server-no-auth)

### Option B: GitHub Copilot CLI

> You need a [GitHub Copilot plan](https://github.com/features/copilot/plans) for this option. Copilot Free works.

1. Install GitHub Copilot CLI by following the [installation guide](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/install-copilot-cli).
2. Verify the installation:

   ```bash
   copilot
   ```

3. Move on to [Step 3](#step-3-use-a-public-mcp-server-no-auth)

### Option C: Claude Code

> You need a [Claude Code](https://code.claude.com/) subscription for this option. For more details on MCP in Claude Code, see the [Claude Code MCP docs](https://code.claude.com/docs/en/mcp).

1. Install Claude Code by following the [installation guide](https://code.claude.com/docs/en/overview).
2. Verify the installation:

   ```bash
   claude
   ```

3. Move on to [Step 3](#step-3-use-a-public-mcp-server-no-auth)

### Option D: Codex CLI

> You need a ChatGPT plan or an OpenAI API key for this option. For more details on MCP in Codex, see the [Codex MCP docs](https://developers.openai.com/codex/mcp).

1. Install Codex CLI by following the [installation guide](https://developers.openai.com/codex/cli).
2. Verify the installation:

   ```bash
   codex
   ```

3. Move on to [Step 3](#step-3-use-a-public-mcp-server-no-auth)

---

## Step 3: Use a public MCP server (no auth)

Now connect your coding agent to a **public MCP server** that requires no authentication. The examples below use the MS Learn documentation MCP server, but you can also try other options:

| Server | MCP Server URL | Description |
| --- | --- | --- |
| [Microsoft Learn](https://learn.microsoft.com/training/support/mcp) | `https://learn.microsoft.com/api/mcp` | MS Learn documentation |
| [DeepWiki](https://docs.devin.ai/work-with-devin/deepwiki-mcp) | `https://mcp.deepwiki.com/mcp` | GitHub repository documentation |
| [French government](https://github.com/datagouv/datagouv-mcp) | `https://mcp.data.gouv.fr/mcp` | French government data |

Follow the instructions for your agent: [GitHub Copilot in VS Code](#github-copilot-in-vs-code--public-server), [GitHub Copilot CLI](#github-copilot-cli--public-server), [Claude Code](#claude-code--public-server), or [Codex CLI](#codex-cli--public-server).

### GitHub Copilot in VS Code — public server

1. Open (or create) the file `.vscode/mcp.json` in your workspace and make sure it contains a server configuration pointed at the Microsoft Learn MCP server URL:


   ```json
   {
     "servers": {
       "mslearn": {
         "type": "http",
         "url": "https://learn.microsoft.com/api/mcp"
       }
     }
   }
   ```

2. Select "Start" on the server in the config file.

   ![Screenshot of Start next to mslearn server in mcp.json](docs/screenshot_vscode_mcpjson_mslearn.png)

3. In the Copilot Chat panel, click the tools icon to confirm the server tools are listed.

   ![Screenshot of tools icon in chat window](docs/screenshot_vscode_configuretools.png)

   ![Screenshot of tools listing for remote-mcp-server](docs/screenshot_vscode_tools_mslearn.png)

4. Ask a question that requires context from Microsoft Learn documentation:

   ```text
   What kind of GPUs are available for Azure Container Apps?
   ```

### GitHub Copilot CLI — public server

1. Add the MCP server using the CLI:

   ```bash
   copilot mcp add --transport http mslearn https://learn.microsoft.com/api/mcp
   ```

2. Ask a question that can be answered by the MCP server:

   ```bash
   copilot -i "What kind of GPUs are available for Azure Container Apps?"
   ```

### Claude Code — public server

1. Add the server:

   ```bash
   claude mcp add --transport http mslearn https://learn.microsoft.com/api/mcp
   ```

2. Verify it was added:

   ```bash
   claude mcp list
   ```

3. Ask a question that can be answered by the MCP server:

   ```bash
   claude "What kind of GPUs are available for Azure Container Apps?"
   ```

### Codex CLI — public server

1. Add the server:

   ```bash
   codex mcp add mslearn --url https://learn.microsoft.com/api/mcp
   ```

2. Verify it was added:

   ```bash
   codex mcp list
   ```

3. Ask a question that can be answered by the MCP server:

   ```bash
   codex "What kind of GPUs are available for Azure Container Apps?"
   ```

> 🔒 **Adding an MCP server is a trust decision.** The server's tool descriptions and results go straight into your agent's context, and its tools may act on your behalf. Only add servers from sources you trust, and review tool calls before approving them.

---

## Bonus: Use an authenticated MCP server

Authentication isn't a focus of this workshop, but if you have extra time, try out an MCP server that requires authentication via the MCP Auth (OAuth 2.1) flow. Many popular MCP servers, like GitHub's, require you to sign in so that they can act on your behalf.

Our recommendation is to use the [Hugging Face MCP server](https://huggingface.co/mcp), as it is easy to create an account there if you don't yet have one, but you can also try other [remote servers that require OAuth](https://mcpservers.org/remote-mcp-servers). Just change the URL to match your selected server.

### GitHub Copilot in VS Code with authenticated server

1. Make sure that `.vscode/mcp.json` contains a server configuration pointed at the Hugging Face MCP server URL:

    ```json
    {
       "servers": {
          "huggingface": {
             "type": "http",
             "url": "https://huggingface.co/mcp?login"
          }
       }
    }
    ```

2. Select "Start" on the server in the config file. 

   ![Screenshot of Start button for Hugging Face MCP server in VS Code](docs/screenshot_vscode_hf_startserver.png)

3. A prompt will pop up asking whether the MCP server can authenticate to Hugging Face. Select **Allow**.

   ![Screenshot of VS Code prompt asking to allow Hugging Face authentication](docs/screenshot_vscode_hf_auth_allow.png)

4. VS Code will ask whether it can open the external Hugging Face authorization website. Select **Open**.

   ![Screenshot of VS Code prompt asking to open the Hugging Face authorization website](docs/screenshot_vscode_hf_auth_redirect.png)

5. If you are not yet logged into Hugging Face, login or sign-in on the page that pops up.

   ![Screenshot of Hugging Face login](docs/screenshot_claudecode_hf_login.png)

6. In the browser, select **Authorize** to grant VS Code access to Hugging Face MCP tools.

   ![Screenshot of Hugging Face authorization screen for Visual Studio Code](docs/screenshot_vscode_hf_consent_screen.png)

7. After authorization, the browser will ask to reopen VS Code. Select **Open**.

   ![Screenshot of browser prompt asking to reopen Visual Studio Code](docs/screenshot_vscode_hf_reopen_vscode.png)

8. Back in VS Code, confirm the Hugging Face MCP server is running.

   ![Screenshot of Hugging Face MCP server running in VS Code](docs/screenshot_vscode_hf_successful.png)

9. Click the tools icon (🔧) and confirm the Hugging Face tools are listed and enabled. 

   ![Screenshot of HuggingFace MCP server tools in VS Code](docs/screenshot_vscode_hf_tools.png)

10. Ask a question that requires context from HuggingFace:

    ```text
    What recent research papers are there about MCP?
    ```

### GitHub Copilot CLI with authenticated server

1. Add the Hugging Face MCP server using the CLI:

   ```bash
   copilot mcp add --transport http huggingface 'https://huggingface.co/mcp?login'
   ```

2. Open Copilot CLI with `copilot`. It should immediately pop open the Hugging Face authorization flow in a browser.

3. If you are not yet logged into Hugging Face, login or sign-in on the page that pops up.

   ![Screenshot of Hugging Face login](docs/screenshot_claudecode_hf_login.png)

4. Select **Authorize** on the Hugging Face consent screen.

   ![Screenshot of Copilot CLI consent screen](docs/screenshot_copilotcli_hf_consent_screen.png)

5. Back inside the Copilot CLI, run `/mcp` and you should see that the Hugging Face server is authenticated:

   ![Screenshot of MCP server listing in Copilot CLI](docs/screenshot_copilotcli_hf_mcplist.png)

6. Ask a question that requires context from Hugging Face:

   ```text
   What recent research papers are there about MCP?
   ```

### Claude Code with authenticated server

1. Add the Hugging Face MCP server:

   ```bash
   claude mcp add --transport http huggingface 'https://huggingface.co/mcp?login'
   ```

2. Open Claude Code with `claude` and run `/mcp` to list configured MCP servers. Select the "huggingface" server.

   ![Screenshot of manage MCP servers in Claude Code](docs/screenshot_claudecode_managemcpservers.png)

3. In the "Hugging Face MCP server" configuration screen, select "Authenticate":

   ![Screenshot of Hugging Face MCP server config in Claude Code](docs/screenshot_claudecode_hf_mcpconfig.png)

   Claude Code will start off the OAuth flow by redirecting to a browser:

   ![Screenshot of message in Claude Code about redirecting to a browser](docs/screenshot_claudecode_hf_oauth_flow_start.png)

4. If you are not yet logged into Hugging Face, login or sign-in on the page that pops up:

   ![Screenshot of Hugging Face login](docs/screenshot_claudecode_hf_login.png)

5. After login, authorize Claude Code to grant access to Hugging Face:

   ![Screenshot of Hugging Face grant screen](docs/screenshot_claudecode_hf_consent_screen_browser.png)

   You should see that auth was successful in both the browser and terminal:

   ![Screenshot of Claude code success](docs/screenshot_claudecode_hf_successful_terminal.png)

6. Ask a question that requires the server to answer:

   ```text
   What recent research papers are there about MCP?
   ```

### Codex CLI with authenticated server

1. Add the Hugging Face MCP server:

   ```bash
   codex mcp add huggingface --url 'https://huggingface.co/mcp?login'
   ```

2. Start the OAuth flow, which opens a browser:

   ```bash
   codex mcp login huggingface
   ```

3. If you are not yet logged into Hugging Face, login or sign-in on the page that pops up, then select **Authorize** on the consent screen.

4. Ask a question that requires context from Hugging Face:

   ```bash
   codex "What recent research papers are there about MCP?"
   ```
