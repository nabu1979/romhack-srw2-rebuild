# 入力場所と確認状態

確認日：2026-10-25。メタデータのみ確認。ゲームファイルはダウンロードしていない。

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

SHA256等のchecksumは今回のメタデータ応答に含まれず、ダウンロード計算もしていない。ファイル名の(JP)だけで地域・版を確定しない。ROM内容、BOOT、volume、track/CUE構成、CRC、SHA256は実装開始指示後の識別対象。

今回ダウンロード、展開、ROM実行、アップロード、フォルダ作成、移動、削除、共有変更は行っていない。将来の成果物保存先も今回新設・確定しない。Gitへ媒体・抽出素材・raw RAM等を追加しない。
