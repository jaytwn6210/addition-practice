# 加法小勇士

給 5–7 歲孩子使用的 Windows 桌面加法練習程式。每回合 10 題，題目的和不超過 10；完成後顯示本次答對題數。程式不儲存個人資料或練習紀錄，也沒有檔案匯入功能。

## 開發與執行

使用 Python 3.14，安裝建置依賴：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe app.py
.\.venv\Scripts\python.exe -m unittest -v
```

答題可點選三個選項，或按鍵盤 `1`、`2`、`3` 選擇由左至右的答案；Enter 會在答題後前往下一題。Tab 和 Shift+Tab 可移動焦點。

## 建立 Windows 安裝包

建置工具固定為 PyInstaller 6.22.3、Velopack 1.2.161 和 .NET SDK 10。`vpk` 必須與 Python Velopack 套件使用相同版本。首次在本機安裝 `vpk`：

```powershell
dotnet tool install vpk --version 1.2.161 --tool-path .tools
```

建立正式更新來源的安裝包：

```powershell
.\scripts\build-release.ps1 -Version 1.0.3 -SourceType Github -Source 'https://github.com/jaytwn6210/addition-practice'
```

腳本會先檢查 `VERSION`，用 PyInstaller `--onedir` 封裝，再由 Velopack 產出 `artifacts/1.0.3/`。指定本機更新來源時必須加上 `-TestBuild`，產物會放在 `.codex_tmp/test-artifacts/`，避免誤作正式版。執行建置時需讓 Python 可以讀取 Tcl/Tk 資源；受限沙箱可能讓 PyInstaller 誤判 Tkinter 不可用。安裝包會包含公開的更新來源網址，**不能把 GitHub 存取權杖放進程式或安裝包**。

使用者首次執行 Setup 安裝。後續啟動會先檢查 GitHub Releases，確認目前是最新版本才開放練習；若找到新版，會彈出只能選擇「立即更新」或「關閉程式」的視窗。檢查、下載或安裝失敗時，只能重試或關閉程式。離線時也無法使用安裝版。直接以 Python 執行原始碼時，若沒有封裝的更新設定，仍可進入畫面供開發使用。每個畫面右上角顯示目前安裝版本。

## GitHub 發佈

`.github/workflows/release.yml` 只接受手動啟動。輸入與 `VERSION` 相同的版本號；`publish` 預設為 `false`，僅建立可下載的 Actions 建置產物。確認儲存庫、版本及建置結果後，才以 `publish: true` 建立正式 GitHub Release。正式版的程式碼必須先放入目標 GitHub 儲存庫，才能使用這個工作流程。

更新來源預設使用無須登入的公開 GitHub Releases。若程式碼需放在私有儲存庫，應另外提供公開的更新來源；不可把私人儲存庫權杖包進用戶端程式。

安裝與更新必需的檔案是 `AIProgramDesign.AdditionPractice-win-Setup.exe`、`AIProgramDesign.AdditionPractice-<版本>-full.nupkg` 和 `releases.win.json`；`vpk upload` 也會一併上傳相容舊版用的 `RELEASES`。由 `vpk upload github` 管理 Release 檔案；不要只手動上傳 Setup。本機升級測試包的更新來源是本機資料夾，**不可直接上傳作為正式版**。

目前測試包未簽章。正式公開發佈前應配置 Windows 程式碼簽章，降低 Windows SmartScreen 與防毒誤攔風險。程式資料若將來需要持久保存，應放在安裝目錄之外；Velopack 更新時會取代安裝目錄的 `current` 內容。
