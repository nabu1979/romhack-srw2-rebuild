# romhack-srw2-rebuild

PS1版『第2次スーパーロボット大戦』のゲームシステムを維持し、SRW3・EXと同じ観点で操作・表示・読込みを改善するプロジェクトです。

## 試用版配布済（2026-11-03）：F方式統一 v3

本人の追加指示 `1793666197.025549` に基づく[調査・限定変更・検証](analysis/f-style-v3/README.md)。受入済v2は変更せず保持する。新v3は試用段階であり、本人の実画面確認・完成受入は未了。BGM準備→確認UIは原SRW2で既にFと同じため変更せず、MISS/hit0とF表示metadataの差分に限定する。

[v3配布フォルダ](https://drive.google.com/drive/folders/1c-ai-SgvmMioObQVnRSWD3eHUZSATH7Y)にソースZIP・試用CHD入り4分割ZIP・説明書・検証情報（全8件）を保存。全件のDrive全byte読戻し・再結合ZIP CRC・CHD SHA一致とowner-onlyを確認済み。[配布識別記録](analysis/f-style-v3/DISTRIBUTION.json)。原v2は保持、実画面確認・v3完成受入は未了です。

## 現在地（2026-10-26）：v2完成品受領済み

**2026-10-26、本人はSlack thread `1792927588.726589`、message `1792974055.982999` で「すべて正常に動作している。完成品として受領する。repo更新して」と報告。v2を本人の試した範囲で全正常・完成品受領済みとして正式採用する。全MAP・全技能・全campaignの網羅試験や音楽性能の定量測定まで保証するものではない。**

- 原プロローグ8ナレーション分岐を除外、mode10のR1保持中は最大6更新。
- MAP背景上のタイトル、音声抑止・hold/fade短縮。全33描画jobsは保持。
- □の正規戦闘開始確認からordinary限定skip、原計算・共有後処理・結果確定を保持し数字/HPゲージ表示。特殊結果等は原アニメへfallback。
- 8 MiB対応DuckStation向け、音楽rawを元lowRAMへ再利用し限定MAP索引も統合。
- **正式採用v2**：本人が英語表示の残存を確認したため、英語描画のみ除去。タイトル終了時の暗転もなくし、日本語タイトルだけ消してMAPへ戻す限定変更を収録し、v2を同じ非公開agent-workへ配布済み。
- **対象なし**：MAP兵器およびタイトルの人物カットインは第2次にはないとの本人訂正により、除去の調査・実装を停止しました。
- 会話枠・精神/バランス変更、画像cache、APK/PortMasterは対象外。

[統合内容・検証・限界](docs/INTEGRATION.md)を参照。原PS1ゲームプレイを維持する方針は変えず、先行作のアドレスやデータ配置を無検証で移植しません。

## 読む順序

1. [現行範囲と停止条件](requirements/CURRENT_SCOPE.md)
2. [参照基準・適用計画](docs/PORTING_PLAN.md)
3. [Drive入力の確認状態](docs/INPUTS.md)

Driveには [romhack-srw2-rebuild](https://drive.google.com/drive/folders/1mzQJy0_qk9r6T-pPf8otuDtiOCxiGS-_) とその [game-images](https://drive.google.com/drive/folders/1mhJTVbKI-Wc5R8xWvekO8QfJjkSxiWbX) を確認しました。親フォルダは [Projects](https://drive.google.com/drive/folders/1KgyiayZXzj0Eg86KH8S0_CRJ1N9dndQO) です。game-images内の `Dai-2-Ji Super Robot Taisen (JP).zip.001` ～ `.004` を専用フォルダ一覧と個別メタデータで確認しました（合計347,309,307 bytes）。初回の検索0件は探索方法の不足で、入力不在ではありません。取得したZIP内はCHD 1本でした。hash・ヘッダの確認結果と未確認事項は[入力記録](docs/INPUTS.md)を参照。

## 参照結果と限界

SRW3は本人の確認範囲で正常・スキップ成功として完成固定。EXはv6のスキップ確認後、v7についても本人が正常動作を報告し、candidateではないとしています（本人の試用範囲に限る）。EXの正式採用記録は `e6d8a371f3387f980c18051faa42722708fa0c6d` を再確認しました。先行作の合格をSRW2の動作保証にはしません。詳細と固定commitは[適用計画](docs/PORTING_PLAN.md)に記載しています。

Gitには自作ソース・再現手順・要件・hash・集約検証のみを保存し、ROM/CHD/BIN/BOOT/BIOS・抽出素材・セーブ・raw RAM・ゲーム由来生成コード・認証情報は含めません。原媒体・既存成果物・他repoを変更しません。完成媒体の非公開配布以外の共有変更・原本整理/削除は行いません。

原版の識別と媒体所有範囲：[ORIGINAL_BASELINE](docs/ORIGINAL_BASELINE.md)。ロード基盤は原BOOT全hash・全body CRCとhook preimageを必須にする方針で、合成モデル検証とゲーム実動を区別します。

## 検証の区別

初回v1の本人message `1792969925.465869` の確認対象は**プロローグ早送り・戦闘スキップのみ**。[本人試用記録](docs/CANDIDATE_V1.md#本人の初回試用2026-10-25)を参照。その後のv2は上記の全正常・完成受領報告を受けて正式採用しました。本人の試用範囲の詳細なMAP・技能一覧や定量性能値は報告されておらず、網羅検証の証明には拡張しません。

[loader](implementation/loader/README.md)、[media writer](implementation/media/README.md)、[演出](analysis/presentation/README.md)、[戦闘skip](analysis/battle-skip/README.md)、[音楽](analysis/music-cache/README.md)、[索引](analysis/map-start-index/README.md)を統合済み。部品文書に残る「未統合」は部品検証時点の記録で、現在の統合状態はこのREADMEと[統合記録](docs/INTEGRATION.md)を正とします。

全source hash・領域・hookを照合し、57sectorだけ変更した新規媒体の全byte差分、逆復元、原本不変、音声不変を確認。モデルでは原calleeのstubを含むためゲーム実動合格とは区別します。8 MiB設定でcold bootし、旧版/他作stateは混用しません。

## 比較基準v1の配布（保持）

[非公開agent-work](https://drive.google.com/drive/folders/1Z9fN7XbG5UWFNosxK2Uy8aZMbdjrTtbn) に `SRW2_candidate_v1.zip.001`〜`.004` と説明・検証情報を保存済み。全7ファイルのDrive再取得全byte一致、shared=false・ownerのみを確認しました。4本を同じ場所に置き、7-Zip等で`.001`を開いてCHDを展開します。CHDは347,526,549 bytes、SHA256 `f7bc713a6b2207899bcc570a8e01acb4f73d1a31fad0ff289b8983d7e8240b4c`。

本人の「反映すること」（message `1792966760.127399`）でmain反映と非公開配布の明示承認を受領。公開共有・権限変更・原本削除は行いません。[成果検証記録](docs/CANDIDATE_V1.md)を参照。

## 完成品v2の配布

本人message `1792971432.872799` と `1792971495.828519` に基づく[限定変更・検証記録](docs/CANDIDATE_V2.md)。v1は比較基準として保持し、正常報告のあったプロローグ早送り・戦闘skipの処理は変更しません。v2は本人の全正常報告により完成品として受領済みです。追加実装・改名待ちではありません。

v2配布：`SRW2_candidate_v2.zip.001`〜`.004`。全7ファイルのDrive再取得全byte一致・非公開確認済み。v1も保持しています。v2 CHD SHA256 `511a3a5bbdf71bc7e1282efdd81a55b8af98181074b87fa0e072e416883dd6e4`（347,526,543 bytes）。

既存配布名 `SRW2_candidate_v2.chd` / `SRW2_candidate_v2.zip.001`〜`.004` は変更しません。名前のcandidateは配布時の名称で、現在の完成状態とは別です。今回の更新はrepoの受領記録のみで、CHD/ZIP/Driveファイルの内容・名称・権限は不変です。配布時点のREADME/manifestの候補・未確認表記は履歴として保持し、現在の採用状態は[受領記録](docs/CANDIDATE_V2.md)を正とします。

