# iSH 操作說明（候選，未在 iPhone 實機測試）

此套件在 Linux x86_64／Python 3.12 環境完成測試；iSH 是 Alpine/musl 的模擬環境。PyMuPDF 與 sherpa-onnx 的 Linux glibc wheel 不保證可安裝在 iSH；不得將下面指令當作成功安裝證據。

1. 下載私人 ZIP，將檔案解壓後放入 iSH 可存取、由本人授權的本機目錄。
2. 核對 `sha256sum -c SHA256SUMS`。核心可先獨立驗證：

```sh
apk add python3
sh G-Lingua-Omega.sh --verify-core
```

3. 檢查套件可用性，不使用未知來源的二進位：

```sh
apk search -x tesseract-ocr
apk search -x py3-pymupdf
apk search -x ffmpeg
```

若對應套件確實存在，依照 iSH 當前 Alpine 版本與官方包名安裝，先驗證 `python3 -c 'import fitz'`、`tesseract --list-langs`、`ffmpeg -filters` 是否包含 flite。若缺少元件，停止，不繞過架構限制。完整 OCR/TTS 建議使用已驗證的 Linux 本機環境；私人文件不應送到公開 GitHub Actions。

```sh
sh G-Lingua-Omega.sh book.pdf --ocr --lang eng --reverify --start 1 --end 4 --out review-output
sh G-Lingua-Omega.sh text.txt --tts --tts-lang en-US --format all --out narration-output
```

神經普通話模型僅 Linux CPU 實測。iPhone/iSH 尚未驗收。所有資料由本人指定輸入，輸出另存，不覆寫來源。
