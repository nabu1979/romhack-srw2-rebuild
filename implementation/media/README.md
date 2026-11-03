# SRW2媒体境界とloader独立確認

媒体writerの原版境界・再現契約。v1〜v3の媒体検証は完了し、[現行再現手順](../../docs/REPRODUCING.md)と[本人確認](../../docs/VALIDATION.md)を別記する。自作EX媒体工具の共通sector式とstream writerを再利用し、SRW2の原入力を独立照合した。

## 確認済み

- 原Track1 232,520 sectors／546,887,040 bytes、SHA256 `010e981ab2a1df3e44dce47d22193431035fffb6cb9a4f70e337f856f4569ba9`。
- 原Track2 13,650 sectors／32,104,800 bytes、SHA256 `2fbf5a94ffc8b475741529c4a95d580c937ca37db31db227e0d6c7a917a1e95f`。
- PVD volume `SLPS_02406`、246,170 sectors、root LBA22/2048B、25 entries。rootは1398B使用、650B空き。
- data内の最後の既存割当は232370 exclusive。232370..232518の149 sectorsは全zero・正しいaddress/mode・再生成EDC/ECC一致。
- 232519は元のparity例外。SHA256 `d65abce546d93880bdcaf65e42e2b4f68bb5f66e886ece1e93b06efcab0c470c` を固定し不変更。
- 新wrapper 19 sectors、core32 sectorsを232370..232420に配置する候補は既存全extentと非重複。rootにはSRW2MOD.EXE/SKIP.BINの新recordを追加できる。
- combined原CUEのaudio INDEX00は232520、INDEX01は232670。split出力はtrack2にpregap150を含む全13,650 sectorsをそのまま保持し、INDEX00=00:00:00／INDEX01=00:02:00とする。派生CUEは原CUEと同byteではなく同track境界を表す。

## Loaderレビュー

SRW2原BOOTはload `80010000`、load size `12B800`、end `8013B800`。staging `801E0000..801E8000` とwrapper code `801E8000..801E9000` に非重複。元stack `801FFFF0` も別範囲。wrapperはBIOS読込みをlowRAM stagingへ限定してCRC後にcoreへコピーし、全patch preimageを先に検査する。probeは専用wordを4bankで保存して逆順復元、2MiBではauxを読まず原targetへ戻る。原target/header破損は停止、aux破損は元targetへfallback。flushはresident init前とhandoff前。

今回レビューで追加の構造不具合は発見していないが、原版実動／BIOS／IRQ/DMAの実環境確認ではない。core initが失敗せず戻ること、全layout非競合、最終BOOT変換hashとloader契約の一致は統合側の責務。loader make_contractは原BOOTと独立レビュー済みpresentation変換hashを明示的に許可する。新たな変換を加える場合も同じ独立照合が必要。任意hashを通す緩和にしない。

## 統合BUILD契約

`schema="srw2-integrated-build-v1"`、`boot_sha256`（原BOOT）、`whole_core_layout_reviewed=true`、`core_sha256`、`wrapper_sha256`、`loader_contract.target_sha256`を必須とする。

任意`replacements`は最大3件、以下のoriginal ISO名だけを許可する。

- `SLPS_024.06`（同size・同EXE header）
- `SECOND/2_SCE.BIN`（同allocation）
- `SECOND/MAP_EFF.BIN`（同allocation内appendを許可、末尾padding zero必須）

各行は `iso_path`, `artifact`（basenameのみ）, `sha256`, `original_sha256`。BUILD/PLAN全体の期待hashを呼出元が明示し、独立レビュー済みの同一artifactを使用する。plannerはgameplay意味を証明しない。最終wrapperの再生成一致とhook契約は統合側で検証する。

## 検証

`python -m unittest discover -s . -p test_media.py -v`：8合成テスト。原preimage拒否、symlink/既存出力拒否、逆復元全byte hash、変更集合完全一致、sector再生成、派生CUE境界等を確認。

`../loader/test_crc.py`はrepo/implementation/loaderの生成CRCを独立delay modelで直接実行し、stdlib zlibと比較する。loaderの既存統合試験ではCRCをstubするため、その補完。実BIOS/ゲーム実動の代替ではない。

`plan_media.py`はread-only。`apply_media.py`は新規outputディレクトリだけにBIN/CUEを書き、原全hash、限定sector差分、全再読込み、逆復元SHA、音声全byteコピー、manifest読戻しを検証する。CHD生成・アップロード・原本変更は含めない。失敗出力は自動削除・再利用しない。

## CLI例（統合レビュー後のみ）

```sh
python plan_media.py --track1 /private/track1.bin --track2 /private/track2.bin \
  --core-dir /private/reviewed-build --expected-build-sha256 "$BUILD_SHA" > /private/PLAN.json
# PLAN本文をレビューし、その全byte SHA256を別途記録する。
python apply_media.py --track1 /private/track1.bin --track2 /private/track2.bin \
  --core-dir /private/reviewed-build --plan /private/PLAN.json \
  --expected-build-sha256 "$BUILD_SHA" --expected-plan-sha256 "$PLAN_SHA" \
  --output /private/new-candidate
```

出力名は固定の `track1.bin`, `track2.bin`, `candidate.cue`, `PLAN.json`, `MANIFEST.json`。既存outputは拒否。`BUILD.json`, `CORE.bin`, `WRAP.EXE`とreplacement artifactはhash一致と前後fingerprint一致を必須とする。上記pathは例示で、実際の既存private入力と新規outputを明示する。

