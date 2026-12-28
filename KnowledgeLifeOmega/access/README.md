# 多語知識取得／無障礙有限原型
日期 2026-12-28；只使用原創測試語句及明確開放的書目/來源。非普遍翻譯、OCR 或聽讀品質保證。

- 本地 Tesseract 引擎、英語、繁體中文、法語三個模型；三張原創 300 DPI 單行影像經 NFC/空白正規化均 CER=0。繁中 OCR 原始輸出有空格，並非逐字元完全相同。TSV 信心僅為辨識器分數，不能當成已估計的真實錯誤機率。實驗太小，非跨書籍、版面、字型或語言普適證據。
- 同一原創測試內容保存 UTF-8 TXT、三頁獨立 raster PDF、有效結構 EPUB。中文翻譯為人工固定對照表，只輸入已知原句才返回對照，OCR 不一致即 REVIEW_REQUIRED。沒有自動開放領域翻譯。
- 英語、法語兩個 Piper 1.9.2 CPU 神經 TTS 產生 WAV；FFmpeg 完整解碼通過、最終樣本峰值 26213/32768，未達削波上限。初輪達到32767，保留初輪證據並降低音量。法語模型仍有鼻化音音素映射警告，發音與自然度未經聽者驗收；不能稱為無錯。繁中本輪未重新建立神經引擎；先前本人授權的原生 macOS 美佳能力驗證是真實使用案例，與本輪音質驗證分開。
- Project Gutenberg 《Meno》原典英譯（Benjamin Jowett）下載 TXT 145,456 bytes、EPUB 102,488 bytes，官方書目標示美國公有領域；保留完整來源授權說明，未判定所有法域及第三方素材，私人研究使用；跨地域再散布另查。實際 G 解碼72個 UTF-8 區塊、完整逐位元組還原；這不是人的理解或記憶復原。
- [Tesseract tessdata_best](https://github.com/tesseract-ocr/tessdata_best) 模型與 Apache-2.0 專案，chi_tra/fra 實測雜湊；英語使用系統安裝 traineddata（其確切 SHA 見清冊）。[Piper GPL runtime](https://github.com/OHF-Voice/piper1-gpl)、[English voice card](https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0/en/en_US/ljspeech/medium)、[LJ Speech dataset](https://keithito.com/LJ-Speech-Dataset/) 標示 public domain；[French voice card](https://huggingface.co/rhasspy/piper-voices/tree/v1.0.0/fr/fr_FR/siwis/low)、[SIWIS dataset](https://datashare.is.ed.ac.uk/handle/10283/2353) 標示 CC BY 4.0。用模型聲音生成原創語句，保留出處。模型權重與工具不列入私人交付件或候選公開分支，使用者若重跑須自己核對依賴授權與雜湊。
- 搜尋到的華語 huayan 模型卡 dataset license Unknown、Breeze 模型卡本次無明示授權標籤：不新增分發或取用。本輪僅英法模型實測、繁中 OCR；先前歷史語音可播放不等於授權全世界重製。本方案未加入音樂。

## 選擇性重現
在 Linux 有 Python 3.12、Pillow、Tesseract、Noto CJK/DejaVu、FFmpeg 後，建置隔離 venv，依 piper-requirements.txt 裝套件（僅免費已授權網路）。下載模型到 models/，先比較 OCR 與 TTS 清冊；不符則停止。Tesseract configs/tsv 複製系統原檔。
```sh
python benchmark.py
PIPER_PYTHON=/path/to/venv/bin/python OMP_NUM_THREADS=2 python tts_benchmark.py
```
Piper 隨機合成可能產生不同 WAV hash；既有輸出由清冊固定，重跑評估以解碼、語句來源和音訊規格為界，不宣稱波形必然一致。
