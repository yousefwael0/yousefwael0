import json
import os
import sys
from pathlib import Path
from urllib.parse import quote_plus

import tictactoe as ttt

REPO = "yousefwael0/yousefwael0"
PROFILE_URL = "https://github.com/yousefwael0"
ROOT = Path(__file__).resolve().parent.parent
STATE_PATH = ROOT / "tictactoe" / "state.json"
README_PATH = ROOT / "README.md"

START_MARKER = "<!-- TICTACTOE:START -->"
END_MARKER = "<!-- TICTACTOE:END -->"

CELL_ICONS = {
    ttt.X: "❌",
    ttt.O: "⭕",
    ttt.EMPTY: "⬜",
}


def load_state():
    return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(state):
    text = json.dumps(state, indent=2) + "\n"
    STATE_PATH.write_text(text, encoding="utf-8")


def issue_url(title, body):
    encoded_title = quote_plus(title)
    encoded_body = quote_plus(body)
    return f"https://github.com/{REPO}/issues/new?title={encoded_title}&body={encoded_body}"


def format_pos(row, col):
    return f"({row + 1}, {col + 1})"


def render_board_html(state):
    board = state["board"]
    playable = state["status"] == "playing"
    lines = ["<table>"]

    for r in range(3):
        lines.append("  <tr>")
        for c in range(3):
            cell = board[r][c]
            icon = CELL_ICONS[cell]
            if cell is ttt.EMPTY and playable:
                title = f"tictactoe:move:{r},{c}"
                body = f'Click "Create" below to play row {r + 1}, column {c + 1}. The AI will reply in ~15 seconds.'
                url = issue_url(title, body)
                cell_html = f'<a href="{url}">&nbsp;{icon}&nbsp;</a>'
            else:
                cell_html = f"&nbsp;{icon}&nbsp;"
            lines.append(f'    <td align="center">{cell_html}</td>')
        lines.append("  </tr>")

    lines.append("</table>")
    return "\n".join(lines)


def render_section(state):
    human = state["human_symbol"]
    status = state["status"]
    stats = state["stats"]

    if status == "playing":
        prompt = (
            f"Your turn (`{human}`). Click an empty square, then click **Create** on the page that opens. "
            "My [CS50 minimax AI](https://github.com/yousefwael0/tictactoe) plays back in ~15 seconds, then refresh this page."
        )
    elif status == "ai_won":
        prompt = "**Game over: the AI won.** Start a new game below to try again."
    elif status == "draw":
        prompt = "**Game over: it's a draw.** That's the best a human can do against minimax. Start a new game below!"
    else:
        prompt = "**Game over: a human actually won?!** Something impossible just happened. Start a new game below."

    new_x_url = issue_url(
        "tictactoe:new:X",
        'Click "Create" below to start a new game playing as X (you go first).',
    )
    new_o_url = issue_url(
        "tictactoe:new:O",
        'Click "Create" below to start a new game playing as O (AI goes first).',
    )

    board_html = render_board_html(state)
    scoreboard = (
        f"**Scoreboard:** AI `{stats['ai_wins']}` | Draws `{stats['draws']}` | "
        f"Humans `{stats['human_wins']}` *(good luck getting Humans above 0)*"
    )

    return "\n\n".join(
        [
            START_MARKER,
            "### Play Tic-Tac-Toe against my CS50 AI",
            prompt,
            board_html,
            f"**Last turn:** {state['last_turn']}",
            scoreboard,
            f"[New Game (Play as X)]({new_x_url}) | [New Game (Let AI go first)]({new_o_url})",
            END_MARKER,
        ]
    )


def update_readme(state):
    readme = README_PATH.read_text(encoding="utf-8")
    section = render_section(state)

    if START_MARKER in readme and END_MARKER in readme:
        before = readme.split(START_MARKER)[0]
        after = readme.split(END_MARKER)[1]
        updated = before + section + after
    else:
        updated = readme.rstrip() + "\n\n---\n\n" + section + "\n"

    README_PATH.write_text(updated, encoding="utf-8")


def start_new_game(state, human_symbol, author):
    board = ttt.initial_state()
    state["human_symbol"] = human_symbol
    state["ai_symbol"] = ttt.O if human_symbol == ttt.X else ttt.X
    state["status"] = "playing"

    if human_symbol == ttt.O:
        ai_move = ttt.minimax(board)
        board = ttt.result(board, ai_move)
        pos = format_pos(*ai_move)
        state["board"] = board
        state["last_turn"] = f"@{author} started a new game as `O`. AI opened at {pos}."
        reply = f"New game started! You're `O`, and the AI opened at {pos}. [Back to profile]({PROFILE_URL})"
    else:
        state["board"] = board
        state["last_turn"] = f"@{author} started a new game as `X`. Your move!"
        reply = f"New game started! You're `X` and move first. [Back to profile]({PROFILE_URL})"

    return True, reply


def play_move(state, row, col, author):
    if state["status"] != "playing":
        return False, f"This game is already over! Click a **New Game** link on the profile to start fresh. [Back to profile]({PROFILE_URL})"

    board = state["board"]
    move = (row, col)
    if move not in ttt.actions(board):
        return False, f"Square {format_pos(row, col)} is already taken. Refresh the profile to see the latest board! [Back to profile]({PROFILE_URL})"

    board = ttt.result(board, move)
    human_pos = format_pos(row, col)

    if ttt.terminal(board):
        state["board"] = board
        game_winner = ttt.winner(board)
        if game_winner == state["human_symbol"]:
            state["status"] = "human_won"
            state["stats"]["human_wins"] += 1
            state["last_turn"] = f"@{author} played {human_pos} and beat the AI!"
            reply = f"You played {human_pos} and somehow beat the AI! [Back to profile]({PROFILE_URL})"
        else:
            state["status"] = "draw"
            state["stats"]["draws"] += 1
            state["last_turn"] = f"@{author} played {human_pos}. Game ended in a draw."
            reply = f"You played {human_pos}. It's a draw! [Back to profile]({PROFILE_URL})"
        return True, reply

    ai_move = ttt.minimax(board)
    board = ttt.result(board, ai_move)
    ai_pos = format_pos(*ai_move)
    state["board"] = board

    if ttt.terminal(board):
        game_winner = ttt.winner(board)
        if game_winner == state["ai_symbol"]:
            state["status"] = "ai_won"
            state["stats"]["ai_wins"] += 1
            state["last_turn"] = f"@{author} played {human_pos}, AI played {ai_pos} and won."
            reply = f"You played {human_pos}. The AI replied at {ai_pos} and won! [Back to profile]({PROFILE_URL})"
        else:
            state["status"] = "draw"
            state["stats"]["draws"] += 1
            state["last_turn"] = f"@{author} played {human_pos}, AI played {ai_pos}. Draw!"
            reply = f"You played {human_pos}. The AI replied at {ai_pos}, it's a draw! [Back to profile]({PROFILE_URL})"
        return True, reply

    state["last_turn"] = f"@{author} played {human_pos}, AI replied at {ai_pos}."
    reply = f"You played {human_pos}. The AI replied at {ai_pos}! [Back to profile]({PROFILE_URL})"
    return True, reply


def handle_issue(title, author):
    state = load_state()
    parts = title.strip().split(":")

    if len(parts) != 3 or parts[0] != "tictactoe":
        return False, f"Unrecognized command. Click a square on the profile to play. [Back to profile]({PROFILE_URL})"

    action = parts[1]
    value = parts[2]

    if action == "new" and value in (ttt.X, ttt.O):
        changed, reply = start_new_game(state, value, author)
    elif action == "move":
        coords = value.split(",")
        if len(coords) != 2 or not (coords[0].isdigit() and coords[1].isdigit()):
            return False, f"Invalid move coordinates. Click a square on the profile to play. [Back to profile]({PROFILE_URL})"
        row, col = int(coords[0]), int(coords[1])
        if not (0 <= row <= 2 and 0 <= col <= 2):
            return False, f"Move out of bounds. Click a square on the profile to play. [Back to profile]({PROFILE_URL})"
        changed, reply = play_move(state, row, col, author)
    else:
        return False, f"Unrecognized command. Click a square on the profile to play. [Back to profile]({PROFILE_URL})"

    if changed:
        save_state(state)
        update_readme(state)

    return changed, reply


def write_output(name, value):
    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as f:
            f.write(f"{name}={value}\n")


def main():
    if "--render-only" in sys.argv:
        state = load_state()
        update_readme(state)
        print("Rendered README.md from state.json")
        return

    title = os.environ.get("ISSUE_TITLE", "")
    author = os.environ.get("ISSUE_AUTHOR", "player")
    reply_file = os.environ.get("REPLY_FILE", "")

    changed, reply = handle_issue(title, author)
    write_output("changed", "true" if changed else "false")

    if reply_file:
        Path(reply_file).write_text(reply, encoding="utf-8")

    print(reply)


if __name__ == "__main__":
    main()
