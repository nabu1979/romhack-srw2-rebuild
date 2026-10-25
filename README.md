# romhack-srw2-rebuild

PS1版『第2次スーパーロボット大戦』のゲームシステムを維持し、SRW3・EXと同じ観点で操作・表示・読込みを改善するプロジェクトです。

## 現在地（2026-10-25）

**本人の「作業開始して」（message `1792954803.583889`）により実作業を開始。原4parts・ZIP全CRC・CHD verify・展開を完了し、BOOT `SLPS_024.06` / volume `SLPS_02406` を識別。SRW2固有の入力・VM・演出・音楽経路を解析中です。ゲーム機能の統合・改修媒体生成・実動確認は未完了です。**
先の文書整備限定を開始指示で解除しました。PS1原処理を維持し、各機能の有無・適用箇所をSRW2媒体から独立に確認します。

- PS1の戦闘・育成・シナリオ・会話・保存を維持。
- 該当演出があればプロローグの対象ナレーション除外と保持入力の早送り、ステージタイトル演出の簡略化を検討。
- □による戦闘演出スキップと数字・HPゲージの結果表示。計算・特殊技能・消費・報酬・結果確定は元処理を保全。
- MAP兵器の人物カットインがあれば、その部分だけを除外する候補。
- 8 MiB RAM設定の対応DuckStation向けCHD単体を目標とし、不変の音楽raw読込み結果の再利用と限定的な索引再利用を個別に検証。
- SRW3のカイの精神変更・会話枠変更、EX固有のアドレスや配置、存在未確認の英語タイトル除外は機械的に移植しません。

## 読む順序

1. [現行範囲と停止条件](requirements/CURRENT_SCOPE.md)
2. [参照基準・適用計画](docs/PORTING_PLAN.md)
3. [Drive入力の確認状態](docs/INPUTS.md)

Driveには [romhack-srw2-rebuild](https://drive.google.com/drive/folders/1mzQJy0_qk9r6T-pPf8otuDtiOCxiGS-_) とその [game-images](https://drive.google.com/drive/folders/1mhJTVbKI-Wc5R8xWvekO8QfJjkSxiWbX) を確認しました。親フォルダは [Projects](https://drive.google.com/drive/folders/1KgyiayZXzj0Eg86KH8S0_CRJ1N9dndQO) です。game-images内の `Dai-2-Ji Super Robot Taisen (JP).zip.001` ～ `.004` を専用フォルダ一覧と個別メタデータで確認しました（合計347,309,307 bytes）。初回の検索0件は探索方法の不足で、入力不在ではありません。取得したZIP内はCHD 1本でした。hash・ヘッダの確認結果と未確認事項は[入力記録](docs/INPUTS.md)を参照。

## 参照結果と限界

SRW3は本人の確認範囲で正常・スキップ成功として完成固定。EXはv6のスキップ確認後、v7についても本人が正常動作を報告し、candidateではないとしています（本人の試用範囲に限る）。EXの正式採用記録は `e6d8a371f3387f980c18051faa42722708fa0c6d` を再確認しました。先行作の合格をSRW2の動作保証にはしません。詳細と固定commitは[適用計画](docs/PORTING_PLAN.md)に記載しています。

Gitには自作ソース・再現手順・要件・hash・集約検証のみを保存し、ROM/CHD/BIN/BOOT/BIOS・抽出素材・セーブ・raw RAM・ゲーム由来生成コード・認証情報は含めません。原媒体・既存成果物・他repoを変更しません。Driveへのアップロード、共有変更、整理・削除は今回の範囲外です。

原版の識別と媒体所有範囲：[ORIGINAL_BASELINE](docs/ORIGINAL_BASELINE.md)。ロード基盤は原BOOT全hash・全body CRCとhook preimageを必須にする方針で、合成モデル検証とゲーム実動を区別します。

## 実装基盤（ゲーム改修の統合前）

[loader](implementation/loader/README.md) と [新規出力専用media writer](implementation/media/README.md) のSRW2専用基盤を追加。原BOOT全hash・preimage・全領域所有権を必須とし、既存原本を上書きしない。loaderモデル11ケース＋2境界、CRC実命令モデル8長さ、原入力4負例、media合成8件、hook target decode4件を確認。ゲーム機能の統合・CHD生成・本人実動はまだ未完了です。

[音楽raw cache部品](analysis/music-cache/README.md) と [MAP開始の限定索引部品](analysis/map-start-index/README.md) はSRW2原処理のbindingを独立に照合し、原callerを使うモデル・負例・独立レビューを完了。共有status storeへの別入口とSDK補助busyをレビューで発見して修正済みです。まだ統合前で、cold init・root reset無効化・全hook/領域監査を完了条件に残しています。実音声・性能・ゲーム動作の検証ではありません。

[演出部品](analysis/presentation/README.md) は第2次の8ナレーション分岐・mode10限定R1・MAP背景上のタイトル（音声/待ち/fade）を用意。元callback等価64ケース、R1合成10ケース、MAP描画flag原命令18ケース、分岐/差分/負例を確認しました。全33タイトル描画jobsは維持し、英語・人物・MAP兵器cut-in除去は初回未収録です。戦闘skipの固有副作用・所有権監査後に統合します。
