# v1.0.3 發佈與更新驗證

- 12 項 `unittest` 通過；本機 PyInstaller `--onedir` 與 Velopack Setup 建置成功。
- full nupkg 內含 `VERSION=1.0.3`、公開 GitHub 更新來源及 `_tkinter.pyd`；更新資訊的版本為 `1.0.3`。
- GitHub Actions 建置與發佈工作成功，公開 Release 含 Setup、full nupkg、`releases.win.json` 與 `RELEASES`。
- 在專案的隔離目錄安裝 `1.0.2`，啟動後偵測到「必須更新版本」視窗；按下「立即更新」後，從 GitHub 下載並升級至 `1.0.3`。
- 隔離安裝目錄外的 `keep.txt` 在升級後保持 `KEEP-ME`。未操作使用者原有安裝或資料。
- 發佈包未簽章，Windows 可能顯示 SmartScreen 提示。
