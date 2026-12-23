# dotfiles

用一支 script 把新的 macOS 還原成慣用的開發環境：zsh + starship、Homebrew、Ghostty、VS Code / Zed / Antigravity。

## 安裝

已經裝好 Claude Code 的話，直接跟它說：

> 照 https://github.com/Subaruuuu/dotfiles 的 AGENTS.md 還原我的開發環境

手動安裝：

```sh
mkdir -p ~/dotfiles
curl -fsSL https://github.com/Subaruuuu/dotfiles/archive/refs/heads/master.tar.gz \
  | tar -xz --strip-components=1 -C ~/dotfiles
~/dotfiles/install.sh
```

裝完開一個新的 terminal，再設定 git 身分（刻意不放進 repo；不要用 `--global`，會寫進 repo 裡的 `.gitconfig`）：

```sh
git config --file ~/.config/git/config user.name  "Your Name"
git config --file ~/.config/git/config user.email "you@example.com"
```

<details>
<summary>之後想用 <code>git pull</code> 更新</summary>

tarball 沒有 `.git`，要補接上遠端：

```sh
cd ~/dotfiles
git init -b master && git remote add origin https://github.com/Subaruuuu/dotfiles.git
git fetch origin && git reset --mixed origin/master
git branch -u origin/master master
```

</details>

## install.sh 做了什麼

| 步驟 | 內容 |
| --- | --- |
| `brew` | Xcode CLT、Homebrew、`brew bundle` |
| `zsh` | oh-my-zsh 與 autosuggestions / syntax-highlighting |
| `symlink` | 把設定檔連回 repo（見下表） |
| `node` | 用 nvm 裝 node 14.19.3 / 22.14.0 與全域 npm 套件 |
| `nvim` | clone [nvim-config](https://github.com/Subaruuuu/nvim-config) |
| `editors` | 裝 VS Code 非 Default profile 與 Antigravity 的擴充 |
| `iterm2` | 匯入 iTerm2 偏好設定 |

每一步都可以重跑，也可以只跑其中幾步：`install.sh symlink`、`install.sh brew node`。

`symlink` 連的檔案：

| repo | 連到 |
| --- | --- |
| `links/.foo.symlink` | `~/.foo` |
| `config/<path>` | `~/.config/<path>` |
| `ghostty/config.ghostty` | `~/Library/Application Support/com.mitchellh.ghostty/` |
| `vscode/profiles/node/settings.json` | VS Code（Default profile） |
| `antigravity/settings.json`、`zed/settings.json` | 各自的設定目錄 |

既有的檔案會先改名成 `*.dotfiles-backup`。**在已經在用的機器上，跑之前先確認現有設定已經併進 repo**，不然會整批換成 repo 版本。

## 同步本機狀態回 repo

symlink 的設定檔本來就同步。其他的用這支倒回來，再看 `git diff`：

```sh
~/dotfiles/scripts/dump.sh
```

它會更新 Brewfile、iTerm2 plist、VS Code profile、Antigravity 擴充清單。本機裝著、但不想放進 Brewfile 的套件，加進 `Brewfile.exclude`。

## 測試

```sh
~/dotfiles/scripts/test.sh
```

在沙箱 HOME 裡跑完整流程，會改動系統的指令都換成 stub，不會動到本機。`brew bundle` 實際下載、`chsh`、`nvm install` 測不到，要驗證只能開一個乾淨的 macOS 使用者帳號來跑。

## 注意事項

- iTerm2 開著時不會匯入設定，因為它退出時會把設定寫回去。在新機器上請從 Terminal.app 或 Ghostty 執行。
- VS Code 開著時，`editors` 不會寫入 profile 的 `settings.json`。
- `vscode-neovim.neovimInitVimPaths.darwin` 是絕對路徑，換使用者名稱要手動改。
- 沒有納入版控：git 身分、nvim 設定（獨立 repo）、編輯器的對話紀錄與 storage、iTerm2 的配色素材庫。

改這個 repo 的規則與踩過的坑，見 [AGENTS.md](AGENTS.md)。
