# SRW2 candidate v1

初回試用候補。静的・モデル・媒体整合検証済み。本人の試した範囲でプロローグ早送りと戦闘スキップの正常動作報告あり。その他の実動は未確認。対象は8 MiB main RAM対応DuckStation、cold boot必須。旧版/他作のエミュstateを混用しない。

## 内容と限界

[統合仕様](INTEGRATION.md)の演出・ordinary限定戦闘skip/HP表示・音楽raw cache・限定索引を収録。原計算・共有後処理・結果確定を維持し、特殊結果や捕捉不足等は元演出へ戻る。英語タイトルの選別除去は未収録。MAP兵器cut-inとタイトル人物cut-inは本人訂正により第2次には存在せず対象なし。原PS1ゲームプレイを変える精神/バランス変更や別機種仕様移植はしない。全技能・全MAPや全体の実動成功を主張しない。

## 再現と検証

- source commit: `68923d2af7281efbca0597a623a18826286c8f06`。main反映後に全78ファイルを再読込、Git blob hash一致。
- 前回作業領域が再開時に失われていたため、Drive原4partsと保存sourceから再生成。原4parts、ZIP CRC、原CHD SHA、BOOT/track hashを再照合。
- 全58 Python source SHA、BUILD SHA、PLAN SHA、CORE/WRAP、生成CHD全SHAが前回候補と一致。仕様変更や未監査patch追加はない。
- 57sectorだけ変更、全媒体再読込、原trackへの逆復元SHA一致、原本/音声不変。音声pregap150framesと最終data sectorの原parity例外を保持。
- chdman0.276のraw/overall SHA1 verify合格。再展開の両track全byteが生成BINと一致。
- control/input/lifecycle、capture、CPU script寿命、HP guard、index root、initのモデルも再実行し合格。native game calleesにstubを含み、ゲーム起動試験ではない。
- source commitのGitHub check-runsは0件。CI合格とは扱わない。

CHD: `SRW2_candidate_v1.chd`, 347,526,549 bytes。

SHA256: `f7bc713a6b2207899bcc570a8e01acb4f73d1a31fad0ff289b8983d7e8240b4c`

[集約媒体manifest](CANDIDATE_V1_MANIFEST.json) にhashと全差分sectorの集約検証を記録。ROM/CHD/BIN/BOOT/生成machine codeはGitに含めない。

## 配布と試用

[同projectの非公開agent-work](https://drive.google.com/drive/folders/1Z9fN7XbG5UWFNosxK2Uy8aZMbdjrTtbn)。4分割ZIPを同じ場所へ取得し`.001`から展開。README、MANIFEST、PARTSを併記する。説明の更新によりZIP/parts hashは最初の未配布作成時と異なるが、CHD本体は同一。

優先確認：cold boot、プロローグR1、第1話タイトル、通常/移動後/反撃、通常とskip混在/連続skip、HP・消費・結果・イベント・ゲーム内保存。問題時はcandidate名とMAP/操作/再現手順を記録する。

配布完了：全7ファイルをDriveから再取得し全byte一致。フォルダ/ファイルはshared=false・ownerのみ、権限変更なし。[Drive照合記録](CANDIDATE_V1_DRIVE.json)。

## 本人訂正（2026-10-25）

Slack thread `1792927588.726589`、message `1792967551.295369`：「マップ兵器のカットインは第二次にはないよ。」に従い、MAP兵器cut-inとタイトル人物cut-inは未対応課題ではなく対象なし。関連調査を即時停止した。候補v1のCHD/ZIPは変更・再生成しない。配布ZIP内READMEの「未収録」は作成時記録であり、この訂正を正とする。タイトル側の承認済み調査のみ継続する。

同threadのmessage `1792967603.831849`：「タイトルの人物カットインもないよ。」によりタイトル人物cut-inも対象なし。関連調査・実装を停止した。共通jobや類似blockを人物演出と断定しない。英語表記の有無はこの訂正から推定せず、独立した未確認事項として扱う。

外付Drive README（同一file ID）を対象なし表記へ訂正し全文再取得一致。ZIP/CHDは不変。配布MANIFEST/PARTSはREADME単体hashを持たないため変更不要、repoのDrive照合記録だけ新README hashへ同期した。英語削除は実使用未確認のため推測実装せず、今回の有限調査を終了した。

## 本人の初回試用（2026-10-25）

Slack thread `1792927588.726589`、message `1792969925.465869`：

> 試してみた。プロローグの早送りと、戦闘スキップは正常に動作した。

候補v1について、本人が試した範囲で**プロローグ早送りと戦闘スキップのみ正常**と記録する。試用MAP・技能・操作組合せや環境設定の詳細はこの報告では未提示。タイトル演出、音楽cacheの実音声/性能、限定索引、全MAP・全技能、保存等まで検証済みとはしない。全体完成・正式採用・改名の指示とも扱わない。

この更新は試用結果の文書記録のみ。配布CHD/ZIPと実装を変更せず、追加改修・再出力は行っていない。作成時manifestの `runtime_verified: false` は媒体検証時点の記録であり、今回の限定的な本人報告とは区別する。
