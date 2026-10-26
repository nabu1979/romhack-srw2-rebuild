# SRW2 v2 — 完成品受領済み（既存配布名candidate_v2）

v1で本人が正常確認したプロローグ早送り・戦闘skipの処理は保持。新たに本人が確認した英語表示の除去と、タイトル終了→MAP復帰の暗転除去だけを追加収録したv2。本人の全正常報告により完成品として正式採用済み。

## 原ゲームpayload差分：v1から8 bytes

- MAP_EFF `1B6C` / `1CAC` のC3→C4、計2 bytes。英語専用20描画jobの描画bitだけOFF。全33 jobs、日本語等の残13jobs、各待ち・signal・palette・cleanupは実行を続ける。
- MAP_EFF `182E..1830` の終了47とBOOT `80010C8F..10C91` の直後46を、各3 bytesの元branch命令で次命令へ進める。タイトル開始fade、後続10CC1の46、他場面のfadeは保持。

人物cut-inは本作に存在しないため対象外。画像・音楽・戦闘・シナリオ・早送りへの新機能変更なし。

## 英語の帰属

第2次native stage selectorが1〜20話で共用archiveのasset164、21〜26話で165を選ぶ。英語Scenarioラベル・数字・タイトルとそのtrailのjobをscriptとsprite selectorから追い、専用2 draw-enableへ閉じることを確認。共有archive内のasset存在だけで判断していない。以前の164を第3次由来とする探索時分類は誤りで撤回した。

[英語recipe根拠](../analysis/presentation/ENGLISH_TITLE_V2.md)／[終了fade根拠](../analysis/presentation/TITLE_EXIT_V2.md)。SRW3の完成版は2 draw-enableのC3→C4で同期を残す方式だったが、アドレス・job数・対象素材は第2次から独立確認した。

## 終了暗転の境界

原RGB演算はscalarを色から引くので47は暗く、46は明るくする。原native色/fade試験と独立レビューで方向を確定。終了47→46の対を省略すればbright状態を保持する。後続10CC1の46は元々のalready-bright即returnでpaletteを書かない。resource入替はv1でも明るく戻してから行うため、その区間を新しく露出させる変更ではない。元順序・同期を残す。

## 統合と検証

`build_core.py --title-revision v2` で明示選択。default v1の5成果物は元v1と全byte一致。原入力SHA/preimageを保持し、v1 fade operandとの重複は明示した2 bytesだけ許可。v2合成はBOOT3/MAP5の8 bytes以外を拒否する。新BOOT全SHAだけloader許可listへ追加しCRCを弱めない。

英語76 command境界・20spawn初期非描画・再enableなし、全33job保持、原native draw/initializer/scheduler64ケースと2job3frame差分、原色/fade/branchと負例を検証。これらは原命令/モデル検証であり、v2の全画面pixel比較や実機動作確認ではない。

MAP_EFFの全CRCが変わるためHP captureの期待CRC、loaderのBOOT/core CRCも再計算する。これは整合値の更新で、戦闘アルゴリズムや原計算・確定の変更ではない。媒体検証・配布結果は以下に記録。

独立監査：[終了pair/cleanup](reviews/TITLE_V2_EXIT_REVIEW.md)、[draw/scheduler](reviews/TITLE_V2_NATIVE_REVIEW.md)。試験sourceは原入力をCLI指定し、exit試験の通常/-O結果一致を確認。

統合結果：v1比resident core差分はHP bank全CRCの2即値（4 bytes）だけ。全hook・scenario・他resident componentは全byte不変。BOOTは3 bytes、MAPは5 bytes、loader CRC等の整合値は新内容へ追従。原媒体比57sector、追加extent配置はv1と同じ。BUILD SHA `2116a3749566f77ce45777ed1a9786b81b7b953b40bebf26c09279ac7905fb0a`。

## 媒体検証結果

CHD `SRW2_candidate_v2.chd`、347526543 bytes。SHA256 `511a3a5bbdf71bc7e1282efdd81a55b8af98181074b87fa0e072e416883dd6e4`。raw/overall CHD verifyと再展開両track全byte一致、原本逆復元、音声不変、pregap150frames保持を再確認。v1比較では4sectorのみ（原gamepayload8 bytes、resident期待CRC4 bytes、wrapper CRC12 bytesとsector parity）。ZIP全CRCと4parts再連結hashも確認。[媒体manifest](CANDIDATE_V2_MANIFEST.json)。

source commit `29e388d54dbf86621bec7a92399c6c973dd83fe0` の19変更本文とGit blob hashをreadback。check-runsは0件でCI合格とは扱わない。これは配布前の静的・媒体検証記録であり、その後の本人実動報告・完成受領は下記のとおり。

## 非公開配布完了

[agent-work](https://drive.google.com/drive/folders/1Z9fN7XbG5UWFNosxK2Uy8aZMbdjrTtbn)へv2の4parts、README、MANIFEST、PARTSを新規保存。全7ファイルを再取得して全byte一致、shared=false・ownerのみを確認。[Drive照合記録](CANDIDATE_V2_DRIVE.json)。初回001 uploadはtimeoutとなったが、一覧2回でv2未作成を確認して同じ正規toolを一度再試行し成功。重複・上書き・公開共有なし。

v1のCHD/ZIP/配布ファイルは比較基準として保持。利用時は8 MiB設定・cold bootとし、旧版エミュstateは流用しない。配布時は英語のみ非表示・日本語保持・終了時MAPが暗くならないこと、その後の操作・早送り/skipを優先確認事項とした。

## 本人の完成品受領（2026-10-26）

2026-10-26、本人はSlack thread `1792927588.726589`、message `1792974055.982999` で「すべて正常に動作している。完成品として受領する。repo更新して」と報告。v2を本人の試した範囲で全正常・完成品受領済みとして正式採用する。全MAP・全技能・全campaignの網羅試験や音楽性能の定量測定まで保証するものではない。

追加実装・再出力・改名は不要。完成媒体は上記SHA256の同一CHDで、既存配布名 `SRW2_candidate_v2.chd` と分割ZIP名を保持する。今回の変更はrepo文書のみ。Drive上のREADME/MANIFEST/PARTSとZIP内説明は配布時点の記録としてそのまま保持し、その「候補」「未確認」は現在の受領状態ではない。原本・v1・v2の媒体、ファイル名、共有権限は変更しない。
