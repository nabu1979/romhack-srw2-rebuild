# 入力場所と確認状態

確認日：2026-10-25。初回のメタデータ確認と、後続の開始指示による取得・検証を分けて記録する。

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

合計 **347,309,307 bytes**（Driveメタデータ値の合算）。ファイル名と拡張子から分割ZIPとして記録したもので、結合・ZIP CRC・内部ファイルはまだ検証していない。全4件のsharedはfalse。個別ACL監査は未実施で、権限変更はしていない。

## 訂正と未確認事項

初回はsearchで0件となったため未検出と記録したが、専用list_folderで4件を確認できた。探索手段の不足であり、本人の配置誤りや入力不在ではない。今後、検索0件だけでフォルダが空と判断しない。

初回のメタデータ応答にはSHA256等が含まれなかった。開始後のローカル計算値は後段に記録。ファイル名の(JP)だけで地域・版を確定しない。ROM内容、BOOT、volume、track/CUE構成、CRC、SHA256は実装開始指示後の識別対象。

初回文書整備時はダウンロード・展開等を行っていなかった。開始後の取得は後段のとおり。ROM実行、アップロード、フォルダ作成、移動、削除、共有変更は未実施。将来の成果物保存先も今回新設・確定しない。Gitへ媒体・抽出素材・raw RAM等を追加しない。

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

現環境にchdmanがなく、Debian公式mame-toolsを取得・SHA256確認・workspace内展開・実行する操作はauto-reviewで拒否された（外部工具の取得/実行が未承認との判定）。ダウンロードファイル・chdmanはworkspaceに存在せず、取得/実行成功とは扱わない。再試行・迂回せず具体承認待ち。CHD verify・track展開・BOOT/volume/地域版の識別・実装位置確定は未実施。原媒体は変更していない。

### 工具の明示承認と展開完了

本人message `1792955590.728839` の承認後、同じ取得/検証/局所展開を一度再試行して成功。Debian公式 mame-tools 0.276と必要なlibutf8proc3をworkspaceにのみ展開し、システム設定は変更していない。先の工具ブロックは解消した。原CHDのraw SHA1・overall SHA1 verifyに成功し、BIN/CUEへ展開、ISO/BOOTを読み取り識別した。詳細は[原版基準](ORIGINAL_BASELINE.md)。ゲーム実行はしていない。
