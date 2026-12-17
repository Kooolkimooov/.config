# Prevent infinite loop when Oh My Zsh sources the custom directory
if [[ "$__OMZ_RECURSION_GUARD" == "1" ]]; then
  return
fi

# Apply caelestia's current colours right away in local terminals
# (otherwise they only arrive at the next wallpaper change).
if [[ -t 1 && -z $SSH_CONNECTION && -z $TMUX && -r ~/.local/state/caelestia/sequences.txt ]]; then
  command cat ~/.local/state/caelestia/sequences.txt
fi

export CAELESTIA_RECORDINGS_DIR="$HOME/Videos/"

[ "$TERM" = "xterm-kitty" ] && alias ssh="kitty +kitten ssh"

sccsh(){
    scp -r ~/.config/nvim "$1":~/.config/
    scp -r ~/.config/lazygit "$1":~/.config/
    ssh "$1"
}

alias cat="ccat"
alias less="cless"

agents() {
  local name="${PWD:t}"
  name="${name//[.:]/-}"   # tmux disallows . and : in session names

  if tmux has-session -t "=$name" 2>/dev/null; then
    tmux attach -t "=$name"
    return
  fi

  tmux new-session  -d -s "$name" -n claude -c "$PWD" claude
  tmux new-window      -t "=$name" -n codex  -c "$PWD" codex
  tmux select-window -t "=$name:claude"
  tmux attach -t "=$name"
}

ZSH_THEME="bira"

plugins=(
  git
  gitignore
  gh
  z
  pre-commit
  uv
  ssh
  archlinux
  timer
  thefuck
  dirhistory
  command-not-found
  colorize
  fzf
  aliases
  web-search
  zsh-autosuggestions
  zsh-interactive-cd
  zsh-syntax-highlighting
)

TIMER_FORMAT="%d"

# Use a temporary guard so that manual 'source' from .zshrc still works
if [[ -f "$ZSH/oh-my-zsh.sh" ]]; then
  export __OMZ_RECURSION_GUARD=1
  source "$ZSH/oh-my-zsh.sh"
  unset __OMZ_RECURSION_GUARD
fi
