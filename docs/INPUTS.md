# 入力場所と確認状態

確認日：2026-10-25。原4parts・ZIP CRC・CHD verify・track展開・原BOOT識別まで完了。入力識別値と検証根拠を記録する。

## 確定した階層

本人の「プロジェクトのromhack-srw2-rebuildだよ」（Slack message `1792928045.181269`）を受け、親フォルダから再確認した。Drive上の親の実名は **Projects**。

1. [Projects](https://drive.google.com/drive/folders/1KgyiayZXzj0Eg86KH8S0_CRJ1N9dndQO)：`1KgyiayZXzj0Eg86KH8S0_CRJ1N9dndQO`
2. [romhack-srw2-rebuild](https://drive.google.com/drive/folders/1mzQJy0_qk9r6T-pPf8otuDtiOCxiGS-_)：`1mzQJy0_qk9r6T-pPf8otuDtiOCxiGS-_`
3. [game-images](https://drive.google.com/drive/folders/1mhJTVbKI-Wc5R8xWvekO8QfJjkSxiWbX)：`1mhJTVbKI-Wc5R8xWvekO8QfJjkSxiWbX`

親フォルダのメタデータ、Projects直下のfolder検索、SRW2直下およびgame-imagesの専用list_folderを照合した。SRW2直下はgame-imagesのみ、game-images内には次の4ファイル。各ファイルの個別メタデータでもparent IDがgame-imagesと一致した。

## 入力4分割ZIP

| ファイル | bytes | MIME type |
|---|---:|---|
| [Dai-2-Ji Super Robot Taisen (JP).zip.001](https://drive.google.com/file/d/1R1Z6YExbdwUXV0dTzhIeJ3pQVPbPdF6H/view?usp=drivesdk) | 104857600 | application/x-zip |
| [Dai-2-Ji Super Robot Taisen (JP).zip.002](https://drive.google.com/file/d/10pUVyvlZn14Ta2vX0fy0AwepCP1PAlKd/view?usp=drivesdk) | 104857600 | application/octet-stream |
| [Dai-2-Ji Super Robot Taisen (JP).zip.003](https://drive.google.com/file/d/17Tjfdo7UPqYGOmN65PB5hZy6xWVDNvIb/view?usp=drivesdk) | 104857600 | application/octet-stream |
| [Dai-2-Ji Super Robot Taisen (JP).zip.004](https://drive.google.com/file/d/1nZlEpjxFdRmRFwCbkgb_j3EsmAHAKtRi/view?usp=drivesdk) | 32736507 | application/octet-stream |

合計 **347,309,307 bytes**（Driveメタデータ値の合算）。結合・ZIP CRC・内部CHDの検証値は後段を参照。全4件のsharedはfalse。個別ACL監査は未実施で、権限変更はしていない。

## 入力識別の注意

検索0件だけで入力不在と判定しない。専用フォルダ一覧と個別parent IDで確認する。ファイル名の(JP)ではなく、原版hash・volume・BOOTで識別する。原媒体・抽出素材・raw RAM等はGitへ保存しない。

## 実作業開始後の検証（2026-10-25）

本人message `1792954803.583889` の開始指示後に全4partsを取得。上記サイズと一致し、原parts・展開CHDを私的作業領域で読取専用に保全した。

| part | SHA256 |
|---|---|
| .001 | `97b336a1beb4cab3cc476b79c215afb5b7ff2ac1e7cee0ccd9568932b27ce4a0` |
| .002 | `9990b9f59b245b812129506cb06ad46272093ba57b136114ab80bd11abe2e9ab` |
| .003 | `4aa55c40639f09542c052930c4608293e1f43be542d55b64e7bd5ddc8f5e13b8` |
| .004 | `74740d8ab6c197d1617428722c4beffd5c1b8c61036c2efcf3bdd0c8b2741e2d` |

結合ZIPをPython zipfileで全メンバー読み切りCRC検査し、エラーなし。中身は `Dai-2-Ji Super Robot Taisen (JP).chd` 1本、347,309,101 bytes。SHA256は `f413b47d876d286803d6bfd120cd095de417c113079d302676e146f98327d159`。

既存Pythonで読んだ非圧縮ヘッダ/metadataはCHD v5（124B header）、hunk 19,584B、unit 2,448B、logical 602,629,056B。CHT2にはtrack1 MODE2_RAW / 232,520 frames、track2 AUDIO / 13,650 frames / pregap150が記録されていた。これはheaderの自己申告値であり、展開後track整合や音声保全の検証ではない。

本人message `1792955590.728839` の工具実行承認後、Debian公式 mame-tools 0.276とlibutf8proc3をworkspace内に展開して使用。システム設定は変更していない。原CHDのraw SHA1・overall SHA1 verifyに成功し、BIN/CUEへ展開、ISO/BOOTを識別した。詳細は[原版基準](ORIGINAL_BASELINE.md)。この媒体検証はゲーム実行ではない。
