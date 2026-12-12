# The course server

Everyone works on one server during the course. Every tool is installed there, and the data is
already in place. This page says how to log in, where your folder is, and how `tmux` keeps your
work alive. Each practical guide repeats the lines it needs.

## Log in

On your laptop, open a terminal and connect:

```bash
ssh biouser3@bioroom.uv.es
```

Everyone logs in as the same user, `biouser3`. The trainers give the password in the room.

## Your folder

Two things carry your own name: your folder and your `tmux` session.

| Folder | What it is |
| --- | --- |
| `~/course/shared` | The course folder, with the data and the helper scripts. You read from it, and you cannot change anything in it |
| `~/course/users/your-folder` | Your own folder. You work here |

The trainers hand out a list with the name of your folder: the first two letters of your given
name and of each surname. Stay inside your own folder, and never run `rm -r` outside it. Nothing
stops you from writing in another participant's folder.

A practical guide has a box called **Your folder**. Type your folder name there once, and every
command on the site uses it.

## Keep your work alive with tmux

Do every practical inside a `tmux` session. If the Wi-Fi drops or your laptop goes to sleep,
everything that runs in the session keeps running.

```bash
# Start a session, named after your folder and the practical
tmux new -s your-folder-p5
# Go back into it after a dropped connection
tmux attach -t your-folder-p5
# List the sessions open on the server: yours has your folder name
tmux ls
# Close your own session, and stop everything still running in it
tmux kill-session -t your-folder-p5
```

To leave a session without closing it, press Ctrl+B, let go, then press D.

`tmux ls` shows the sessions of the whole room, because everyone is `biouser3`. Close only your
own. Never type `tmux kill-server`: it closes the sessions of the whole room.

## Share the machine

The course server is one machine with 100 cores and 200 GB of memory, and 21 of you work on it
at the same time. Your share is 4 cores and 8 GB. The machine does not stop you from using more.
But a command with more threads takes cores from everyone else, and a program that runs out of
memory can also stop other people's programs. Every command in the guides asks for 4 threads or
fewer. Do not raise those numbers.

## Pasting commands inside tmux

Paste with Cmd+V on a Mac, or Ctrl+Shift+V on Windows and Linux. Three things go wrong often:

* **You paste and nothing appears.** The pane is in copy mode, which `tmux` opens by itself if
  you scroll up with the mouse wheel. Its top right corner then shows a counter such as
  `[0/543]`. Press `q` to leave copy mode, then paste again.
* **You select text with the mouse, and the copy gives you what you had copied before.** Inside
  `tmux` a selection made with the mouse belongs to `tmux`, not to your laptop. Hold Option on a
  Mac, or Shift on Windows and Linux, while you drag.
* **A whole block runs before you can read it.** Each line runs as it arrives. Paste one line at
  a time, read what it printed, and only then paste the next.
