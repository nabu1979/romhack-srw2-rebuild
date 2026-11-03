# 再現方法

## 入力と版

- 対象原版：[ORIGINAL_BASELINE](ORIGINAL_BASELINE.md)、[入力4partsとhash](INPUTS.md)。原BOOT `SLPS_024.06`、原MAP_EFF、原2_SCEを私的領域に用意する。
- v3配布ソース基準：`3dd8085349af968a84d6e85db5f12edf219f8616`。[配布記録](../analysis/f-style-v3/DISTRIBUTION.json)のソースZIP hashと照合する。
- 文書整理後も実装・テスト・検証JSONは変更していない。過去BUILDの全source hash再現には、そのBUILDに対応する固定commitを使う。
- 生成済み改造BOOTを原BOOT用validatorへ渡さない。既存出力・原媒体は上書きしない。

## 生成

repo rootを作業ディレクトリにし、実在する入力と新規出力へ置き換える。

```sh
python implementation/build_core.py --boot /private/SLPS_024.06   --map /private/MAP_EFF.BIN --scenario /private/2_SCE.BIN   --title-revision v2 --out /private/new-build
```

`--title-revision v2`は採用済みタイトルの選択であり、戦闘表示v3の版番号とは別。BUILDのsource hash・領域・hook・全成果物hashを照合する。

[媒体writerのCLIと契約](../implementation/media/README.md)に従い、原split trackとBUILDからread-only PLANを作る。BUILD/PLAN全hashを明示して新規出力へ適用し、57sector限定差分、逆復元SHA、音声/pregap、原parity例外の保全を確認する。CHD生成後はchdman verifyと全track再展開一致を確認する。ゲーム由来成果物はGitへ保存しない。

## 検証

[v3再現・回帰一覧](../analysis/f-style-v3/README.md#再現回帰)に原準備順序・atlas・script・F pixel照合と表示テストのコマンドを記載している。入力を要求する試験には原版を与える。必要な場合は `SRW2_WORK_ROOT/private/identity/BOOT.bin` を使い、loader testには `--support implementation/loader` を指定する。

- [TESTS.json](../analysis/f-style-v3/TESTS.json)：配布時に実行した27 test moduleと結果。27ケースという意味ではない。
- [PRESERVATION.json](../analysis/f-style-v3/PRESERVATION.json)：採用済み機能の保全。
- [CHD_VERIFICATION.json](../analysis/f-style-v3/CHD_VERIFICATION.json)：媒体verifyと読戻し。
- [FINAL_REVIEW.json](../analysis/f-style-v3/FINAL_REVIEW.json)：配布前レビュー。

モデルは原描画・CD/DMA/SDK呼出のstubを含む。[検証状態](VALIDATION.md)の本人動作確認と分ける。実使用は8 MiB対応DuckStationでcold bootし、旧版エミュレーターstateを混用しない。
