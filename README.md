# romhack-srw2-rebuild

PS1版『第2次スーパーロボット大戦』の原ゲームシステムを維持し、操作・表示・読込みを改善する研究・実装リポジトリです。

## 現在の成果

**F方式統一 v3：2026-11-03、本人から「動作確認したよ」と報告あり。**
確認した操作・MAP・技能の個別一覧は未提示です。全ケースの網羅試験や独立した実画面検証の合格へは拡張しません。[本人確認記録](docs/VALIDATION.md)に原文と出典をまとめています。完成品受領済みv2とその媒体も保持します。

- 戦闘準備：原SRW2のBGM要求→完了待ち→最終確認UI→入力は既にF方式。順序を移設せず、同曲継続・取消・音楽cacheを維持。
- 戦闘スキップ：正規の確認画面で□を選び、原計算・共有後処理・結果確定を維持。未分類・特殊結果等は原演出へ戻す。
- 結果表示：Fと同じ原数字/HPゲージscriptと同期を使用。v3でMISSと命中ダメージ0を区別し、数字palette・ゲージ白をFへ合わせる。CPU script/metadataの世代・CRC・貸出・復元の安全性は維持。
- 採用済み機能：プロローグの8ナレーション分岐除外とR1保持早送り、MAP背景上の日本語タイトル・英語表示除去・終了暗転除去、音楽raw cache、限定MAP索引再利用。

## 読む順序

1. [現行仕様・対象環境・変更境界](requirements/CURRENT_SCOPE.md)
2. [研究成果と根拠の索引](docs/RESEARCH.md)
3. [再現方法と検証水準](docs/REPRODUCING.md)
4. [v3の変更内容・安全性・詳細検証](analysis/f-style-v3/README.md)
5. [本人確認と旧版の位置付け](docs/VALIDATION.md)

## 配布

[v3配布フォルダ](https://drive.google.com/drive/folders/1c-ai-SgvmMioObQVnRSWD3eHUZSATH7Y)：修正ソースZIP、CHD入り4分割ZIP、説明書・検証情報、全8件。
[配布識別記録](analysis/f-style-v3/DISTRIBUTION.json)にはファイルID・hash・全byte読戻し結果を保持しています。記録の試用状態とruntime未検証は配布時点の値で、後日の本人確認は[検証状態](docs/VALIDATION.md)を参照してください。

対象は**8 MiB main RAM対応DuckStation、cold boot**。CHDだけでエミュレーター設定は変わりません。旧版・他作のエミュレーターstateは流用しません。

v3 CHD：347,526,859 bytes、SHA256 `22d75ee352fde15a2a7fe733a2b4cd26855f7cb69e73c429f67bbf786908e981`。

旧版は比較・再現用に保持：[v2完成品と配布](docs/CANDIDATE_V2.md)／[v1限定試用と配布](docs/CANDIDATE_V1.md)。配布時のcandidateという名前は変更せず、採用状態と区別します。

## 保存・解釈の原則

Gitには自作ソース、再現手順、要件、hash、集約検証を保存します。ROM/CHD/BIN/BOOT/BIOS、抽出素材、セーブ、raw RAM、ゲーム由来生成コード、認証情報は含めません。媒体・Driveの内容や共有権限は文書整理では変更しません。

原版・入力：[原版基準](docs/ORIGINAL_BASELINE.md)／[入力識別](docs/INPUTS.md)。先行作のアドレス・配置・合格をSRW2へ無検証で適用しません。作業経過より現在の結論を本文に置き、旧版固有の根拠と失敗知見は残します。以前の文書全文は通常のGit履歴から確認できます。
