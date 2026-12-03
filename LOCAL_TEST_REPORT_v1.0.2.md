# v1.0.2 本機驗證

- `python -m unittest -v`：12 項測試通過，驗證加法邏輯、更新失敗封鎖、安裝包缺少更新來源、版本讀取與測試來源設定。
- 實際建立 PyInstaller `--onedir` 與 Velopack Setup；full nupkg 內有 `VERSION`（`1.0.2`）、GitHub 更新來源及 `_tkinter.pyd`。
- 實際渲染首頁、題目、更新錯誤畫面，均顯示 `目前版本 v1.0.2`。
- 實際渲染必須更新彈窗，只有「立即更新」與「關閉程式」，視窗取得模態焦點；按「立即更新」會呼叫下載流程，不能直接進入練習。
- 在隔離資料夾安裝 `1.0.1`，以本機 feed 升級到最後重建的 `1.0.2`，安裝目錄外的 `keep.txt` 保持 `KEEP-ME`。
- 發佈後另於隔離資料夾安裝 `1.0.1`，不使用更新來源覆寫，從公開 GitHub Release 下載並升級到 `1.0.2`；安裝目錄外的 `keep.txt` 仍為 `KEEP-ME`。
- 發佈包未簽章，Windows 可能顯示 SmartScreen 提示。
