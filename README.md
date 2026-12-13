# Teacher Book Club bot
This is my first Discord bot, I made it in python on replit.com. Its purpose is to store a list of books we have/will/want to read in 
our book club. It will post to the book club chat channel upon command to help us keep track of our books.

## [View Discord Demo Here:](https://discord.gg/52vBudgfxk) https://discord.gg/52vBudgfxk

## [View Web Demo Here:](http://34.53.83.79:5000/) http://34.53.83.79:5000/

## Getting Started
To set up the bot locally or on Replit:

1. Create a Discord bot following [the discord.py setup guide](https://discordpy.readthedocs.io/en/stable/discord.html).
2. Copy the bot token into `DISCORD_BOT_SECRET` in the local `.env` file or in the Replit secrets panel.
3. Set `DATABASE_URL` to the PostgreSQL database connection string.
4. Optionally set `BOT_PREFIX`; it defaults to `!`.

For Google Cloud deployment and automatic redeployment, follow [cloud_setup.md](cloud_setup.md).

## Automatic deployment

Pushes to `main` automatically validate the Python sources and deploy the bot to the Google
Cloud VM through SSH. Before enabling this workflow, complete
[Part 9 of the deployment guide](cloud_setup.md#part-9-updating-your-bot-in-the-future).

The setup requires:

- A VM checkout at `~/bot`
- A PM2 process named `teacher-bot`
- A public deployment key in the VM user's `~/.ssh/authorized_keys`
- The matching private deployment key in the GitHub repository secret `VM_SSH_KEY`
- Repository secrets named `VM_HOST`, `VM_USER`, and `VM_PORT`

GitHub hosts the deployment runner. The VM performs the `git pull`, dependency installation,
and PM2 restart. Runtime secrets belong in `~/bot/.env` on the VM, not in GitHub Actions.

## Commands
Prefix all commands with `!`:
- `!add <book> [author] [series]`: Adds a new book with optional author and series to the syllabus.
- `!assign <description> [yyyy-mm-dd]`: Assigns a new assignment for the class. The second argument is an optional due date in yyyy-mm-dd format; if omitted or unparseable it defaults to 2 weeks from today (and any unparseable text is appended to the description).
- `!assignment`: Prints the current assignment for the class.
- `!cmds`: Displays available bot commands.
- `!columns`: Lists all column names in the syllabus table.
- `!complete <identifier>`: Marks a book as complete or incomplete by its name or unique ID.
- `!graveyard [minutes]`: Lists all completed books; optionally auto-deletes after specified minutes.
- `!list_series <series_name>`: Lists all books in a specific series, formatted with authors and order.
- `!remove <identifier>`: Removes a book from the syllabus by name or unique ID.
- `!report_bug <description>`: Reports a bug.
- `!syllabus [minutes]`: Lists all books in the syllabus; optionally auto-deletes after specified minutes. Use 0 for infinite time.
- `!todo [minutes]`: Lists all incomplete books; optionally auto-deletes after specified minutes.
- `!update <identifier> <column> <new_value>`: Updates a specific column of a book in the syllabus.
- `!update_assignment <description>`: Updates the description of the most recent assignment.
- `!url` or `!web`: Prints the current URL for the web application.

## FAQ
If you encounter a `429 Too Many Requests` error, refer to this [Stack Overflow question](https://stackoverflow.com/questions/66724687/in-discord-py-how-to-solve-the-error-for-toomanyrequests).
