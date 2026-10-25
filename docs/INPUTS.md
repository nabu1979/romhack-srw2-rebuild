# 入力場所と確認状態

確認日：2026-10-25。メタデータのみ確認。ゲームファイルは取得していない。

| 項目 | 確認結果 |
|---|---|
| プロジェクト | [romhack-srw2-rebuild](https://drive.google.com/drive/folders/1mzQJy0_qk9r6T-pPf8otuDtiOCxiGS-_) |
| 入力フォルダ | [game-images](https://drive.google.com/drive/folders/1mhJTVbKI-Wc5R8xWvekO8QfJjkSxiWbX) |
| 親子関係 | game-imagesのparent IDが上記プロジェクトIDと一致 |
| 共有状態 | 検索メタデータでは両フォルダshared=false。個別ACL監査は未実施。権限変更なし |
| 原ROM | 本人は配置済みと報告。今回game-imagesの子一覧は0件。ファイルID・名前・サイズ・hashは未取得 |
| 媒体識別 | 未実施。地域/版、BOOT、volume、track構成、CRC、SHA256は未確認 |

プロジェクト直下も再確認し、取得できた子はgame-imagesのみだった。SRW2・第2次・第二次・Dai-2等の名前によるメタデータ検索でも対象ROMを特定できなかった。

一覧が0件だったことは、本人の配置報告が誤り、またはDrive全体に原ROMがないという証明ではない。開始時には入力フォルダを再確認し、必要なら本人に実ファイルの場所を確認する。候補名・既知の品番・先行作のhashをSRW2原版の識別値として埋めない。

今回ダウンロード、展開、ROM実行、アップロード、フォルダ作成、移動、削除、共有変更は行っていない。将来の成果物保存先も今回新設・確定しない。Gitへ媒体・抽出素材・raw RAM等を追加しない。
