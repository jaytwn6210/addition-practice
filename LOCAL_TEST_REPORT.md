# 本機安裝與升級驗證

- 測試版本：`1.0.0` → `1.0.1`，兩者使用目前同一份程式碼作為更新機制驗證；專案沒有真實舊版安裝包，因此這不是既有舊版資料相容性測試。
- 建置環境：Windows 10 x64、Python 3.14.10、PyInstaller 6.22.3、Velopack 1.2.161、.NET SDK 10.0.404。
- PyInstaller `--onedir` 建置紀錄確認包含 `hook-_tkinter.py`、`pyi_rth__tkinter.py` 與 `_tkinter.pyd`。
- 使用 `1.0.0` Setup 的 `--silent --installto` 安裝至 `.codex_tmp/update-test/install`，安裝後 `sq.version` 顯示 `1.0.0`。
- 將 `1.0.1` 的 full nupkg 與 `releases.win.json` 放入 `.codex_tmp/update-test/feed`，啟動已安裝的 `1.0.0`，`sq.version` 變為 `1.0.1`。
- 安裝目錄外的 `.codex_tmp/update-test/user-data/keep.txt` 在升級後仍保留原內容 `KEEP-ME`。
- 升級後的 `AdditionPractice.exe` 有顯示首頁；目前原始碼的 10 題 UI 流程跑完並顯示 10/10 結果。
- 六項 `unittest` 通過。測試包未簽章，且更新來源為本機路徑，不能作為正式 GitHub 發佈包。
- 以 `https://github.com/jaytwn6210/addition-practice` 建立正式 `1.0.1` 套件；封裝內 `release_config.json` 的來源與儲存庫相符，包含 `_tkinter.pyd`，更新資訊中的版本及 SHA256 與 full nupkg 相符。
- 再次使用隔離目錄安裝測試版 `1.0.0`，將**正式 `1.0.1` 的 full nupkg 與更新資訊**放進本機測試 feed，啟動舊版後確認 `sq.version` 由 `1.0.0` 變成 `1.0.1`；安裝目錄外的 `keep.txt` 仍為 `KEEP-ME`。
- Release 公開後，於另一個隔離目錄安裝測試版 `1.0.0`，透過 `ADDITION_UPDATE_SOURCE` 指向 `https://github.com/jaytwn6210/addition-practice`，從 GitHub 下載並升級到 `1.0.1`；安裝目錄外的資料標記仍為 `KEEP-ME`。
- 正式套件目前未簽章。首次對外發佈時，Windows 可能顯示 SmartScreen 提示。
