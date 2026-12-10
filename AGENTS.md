# AGENTS.md

給 AI agent 看的說明：怎麼用這個 repo 還原一台 macOS、怎麼改它、改完怎麼驗證。
給人看的完整說明在 `README.md`，這裡只放 agent 需要照著做的部分。

## 還原一台新 mac

前提：使用者已經用官方方式裝好 Claude Code 並登入。這時機器上可能還沒有 git（Xcode CLT 還沒裝）。

1. 下載 repo（不需要 git）：

   ```sh
   mkdir -p ~/dotfiles
   curl -fsSL https://github.com/Subaruuuu/dotfiles/archive/refs/heads/master.tar.gz \
     | tar -xz --strip-components=1 -C ~/dotfiles
   ```

2. 一步一步跑，每步看完輸出再跑下一步，不要一次跑完整個 `install.sh`：

   ```sh
   ~/dotfiles/install.sh brew
   ~/dotfiles/install.sh zsh
   ~/dotfiles/install.sh symlink
   ~/dotfiles/install.sh node
   ~/dotfiles/install.sh nvim
   ~/dotfiles/install.sh editors
   ~/dotfiles/install.sh iterm2
   ```

   需要人介入的地方，交給使用者自己執行，不要嘗試繞過：

   - `brew`：Xcode CLT 會跳 GUI 安裝視窗；Homebrew 安裝要 sudo 密碼
   - `zsh`：`chsh` 要密碼
   - `editors`：VS Code 開著時不會寫 profile 的 `settings.json`，請使用者先關掉 VS Code
   - `iterm2`：iTerm2 開著時會跳過匯入，請使用者先完全結束 iTerm2

3. 驗證，並把原始輸出貼給使用者：

   ```sh
   ~/dotfiles/scripts/test.sh
   find ~ -maxdepth 1 -type l -exec ls -l {} \; | grep dotfiles
   ls -l ~/.config/git/ignore ~/.config/zed/settings.json \
     "$HOME/Library/Application Support/Code/User/settings.json" \
     "$HOME/Library/Application Support/Antigravity IDE/User/settings.json" \
     "$HOME/Library/Application Support/com.mitchellh.ghostty/config.ghostty"
   brew bundle check --file=~/dotfiles/Brewfile
   ```

   產生了 `*.dotfiles-backup` 的話，列出來告訴使用者，不要自己刪。

4. 收尾，提醒使用者：
   - 開一個新的 terminal
   - 自己設定 git 身分（`user.name` / `user.email`）。這個 repo 刻意不放
   - 想用 `git pull` 更新的話，照 README 的步驟把 `~/dotfiles` 接回遠端

## 在已經在用的機器上跑 install.sh

`install.sh symlink` 遇到既有的實體檔會先備份，再換成 symlink。如果那台機器的設定原本不是連到這個 repo，它的 shell 和 git 設定會被**整批換成 repo 版本**。

所以在不是全新的機器上，跑 `symlink`（或不帶參數的 `install.sh`）之前，先逐一檢查每個目標：

```sh
f="$HOME/.zshrc"; r=~/dotfiles/links/.zshrc.symlink
[ -L "$f" ] && readlink "$f" || diff "$r" "$f"
```

只要有一個目標是實體檔、內容又跟 repo 不同，就停下來，把 diff 拿給使用者決定。不要靠「反正有備份」就直接跑。

## 改這個 repo 的規則

- 設定檔一律用 symlink 指回 repo，不複製。新增一份要追蹤的設定：
  - `~/.foo` → 放 `links/.foo.symlink`
  - `~/.config/<path>` → 放 `config/<path>`
  - 其他路徑 → 檔案放進 repo，在 `scripts/symlink.sh` 的 `APP_SETTINGS` 加一行
  - 三種都要在 `scripts/test.sh` 的 `expected_links` 補上
- `install.sh` 的每一步都必須能重跑：已經裝好就 skip；既有檔案先備份，不覆蓋
- 不進 repo 的東西：git 身分、任何 token 或憑證、每次啟動都會變的狀態（視窗位置、快取、sqlite）
- node 由 nvm 管：Brewfile 不能有 `npm "..."`，也不要加 `brew "node"`
- 改完一定要跑 `scripts/test.sh` 並貼出原始輸出。新加的檢查要先證明它在改動前會失敗

## 同步本機狀態回 repo

`scripts/dump.sh` 會把本機現況倒回 repo（Brewfile、iTerm2 plist）。

`brew bundle dump` 會把本機所有套件都倒回來，包括刻意不放進 Brewfile、但本機還裝著的那些。`dump.sh` 會用 `scripts/lib/brewfile_filter.py` 濾掉兩類東西：

- 所有 `npm "..."` 項目
- `Brewfile.exclude` 列出的項目

跑完還是要看 `git diff Brewfile`。新出現的項目：該留的就 commit；不該留的就加進 `Brewfile.exclude`，再跑一次 `dump.sh`。拿不準的，問使用者。`scripts/test.sh` 會檢查 Brewfile 裡沒有出現排除清單裡的項目。

## 踩過的坑

- **bash 3.2 遇到全形字**：`"$var（"` 會把全形字元當成變數名的一部分。用 `${var}`。`scripts/lib/lint.py` 會抓
- **`set -o pipefail` 加上提早結束的 pipeline**：`ps | grep -q` 之類的寫法會因為 SIGPIPE 回非 0。`lint.py` 會抓
- **macOS 的 grep 沒有 `-P`**：錯誤被 `2>&1` 吃掉後，檢查會永遠回報乾淨。不要用 `grep -P`
- **Brewfile 的 `vscode` 不支援 `profile:`**：非 Default 的 VS Code profile 由 `scripts/editors.sh` 用 `code --profile` 處理
- **VS Code profile 的 `settings.json` 是 CRLF**：python 讀寫要用 `newline=""`
- **iTerm2 退出時會把記憶體裡的設定寫回去**：要在它沒開的時候才能 `defaults import`
- **Ghostty 在 macOS 有兩個設定路徑**：`~/.config/ghostty/` 和 `~/Library/Application Support/com.mitchellh.ghostty/`，後者優先。repo 連的是後者；不要在前者另外放一份
