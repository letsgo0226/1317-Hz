# 真正作業系統虛擬機與 iPhone 控制介面方案（未執行）
本開發環境 Linux x86_64，未發現 qemu-system-x86_64 或 /dev/kvm；故交付 Python 離散事件模擬器。不把 SQLite state／虛擬檔案字典稱作完整 OS VM。以下是待人類授權與設備驗收的部署計畫，不會安裝套件、建立虛擬機、部署服務、啟用網路、分享檔案或控制你的 Mac/iPhone。

## Linux 主機方案
1. 先確認架構、OS 版本、剩餘 RAM/SSD、合法取得的 Linux guest image、QEMU 包版本和來源 SHA-256，並保存 image 唯讀原始副本。
2. 以獨立 guest 建立一 CPU、RAM 512 MiB–1 GiB 起步、2–4 GiB sparse qcow2 上限（試驗建議，非測得需求）。優先單 VM、無 KVM 時 TCG，人工允許才啟動；若需要增資源停止等確認。
3. QEMU 官方文件指出預設 NIC 在一些設定下會自動建立，因此明定 `-nic none`，不使用 host folder sharing、USB、clipboard 或 forwarded port。若 image 已審查並獲授權，候選命令形狀：`qemu-system-x86_64 -accel tcg -smp 1 -m 512 -nic none -drive file=reviewed-copy.qcow2,format=qcow2`。不在本輪執行，實際 guest image、BIOS、架構與 boot 參數須配對。
4. 在 guest 離線由已驗證唯讀來源匯入 G 與研究套件，不允許任意下載或 host credentials。依 install.sh 及 verify.py 驗收，檢查 OS 各 VM 的 ID、不同磁碟、程序資源、NIC 缺席。將 G SHA-256 與狀態出口摘要再核對。
5. 於 guest 安全停止並 flush SQLite 後，人工保存磁碟＋必要 CPU/RAM/device snapshot；僅恢復到副本。完整 VM snapshot 與 SQLite snapshot 的差別須逐項驗證；不可將 branch 影像的合成資產相加。
6. 通過單 guest 後再建第二 guest，不得自動自行複製；手動停止、限額、稽核與沖銷測試；資源超支停止。物理體感、真實 network isolation 和 power-loss 測試目前 UNKNOWN。

[QEMU invocation](https://www.qemu.org/docs/master/system/qemu-manpage.html)；[disk images and full snapshots](https://www.qemu.org/docs/master/system/images.html)，[qemu-img](https://www.qemu.org/docs/master/tools/qemu-img.html)。

## macOS / UTM / Apple Virtualization
Python CLI 使用 POSIX shell；macOS public CI 測試的是 Python，不代表你的 Mac 實際硬體驗收。完整 VM 可採相容架構 guest 的 UTM 或 Apple Virtualization Framework；後者設立 VZVirtualMachineConfiguration、選正確 Linux boot loader/image、CPU/RAM、獨立 storage，而 networkDevices 保持空、檔案分享關閉，validate() 後才允許啟動。須具備相應 entitlement 及平台支援，禁止代改權限。Apple Silicon 使用 aarch64 guest，Intel 使用 x86_64 guest；不同架構是模擬而不是原生硬體虛擬化。資源建議同前，實測後修正。
[Apple virtualize Linux](https://developer.apple.com/documentation/virtualization/virtualize-linux-on-a-mac)；[configuration](https://developer.apple.com/documentation/virtualization/vzvirtualmachineconfiguration)；[UTM system](https://docs.getutm.app/settings-qemu/system/)。

## iPhone 可用控制介面研究
優先把 iPhone 當作人工控制器而非金融所有者或 hypervisor。方案 A：授權後在已裝 Python 的 iSH/相容 local shell 嘗試 offline command-line（iOS filesystem、resource 模組、subprocess 支援需實機測試）。輸入分開為「指定 VM」、「讀取 / 快照 / 分支 / 停止」與 JSON；檔案匯出只含合成狀態或雜湊，不含真實私人金融資料。控制人需確認操作，停止憑證不得由快照重置。
方案 B：UTM SE 無 JIT 的慢速模擬器，可研究精簡 Alpine guest；官方指出 iOS hypervisor 限制，iPhone 不應被宣稱已有硬體虛擬化。不得 jailbreak、sideload、規避 Apple/PayPal 限制或預設已安裝。沒有實機，兩案均 NOT IMPLEMENTED。
方案 C：未來由人工啟動 Mac 離線安全同步 JSON，手機只查看匯出資料，採人類授權的 bounded commands；實際網路服務需另行授權。不建立 server、不公開 Site、不使用 remote control/HTTP。
[UTM iOS instructions](https://docs.getutm.app/installation/ios/)。
