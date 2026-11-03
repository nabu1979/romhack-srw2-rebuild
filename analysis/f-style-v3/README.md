# F方式表示への統一 — v3研究結果（2026-11-03）

正本指示: Slack thread `1792927588.726589`, message `1793666197.025549`。
本人動作確認: 2026-11-03、[原文と確認範囲](../../docs/VALIDATION.md)。配布時検証と本人報告を区別する。
基準: 完成受入v2 main `f24a5b130d9b2c3268012328ad1bc5c77d1992e3`。

## 実コードで確認した変更不要部分

原SRW2は BGM要求 `11CDD` → queue完了待ち `11CDF` → 数値付き確認UI `11D16` →敵/自軍入力の順。Fと同じ順序であり移設しない。同曲ready時の五つの準備要求省略、取消・再選択、音楽cacheも維持する。NEW固有の枠先行表示/ラスタ修復は輸入しない。

数字182B、ゲージ162Bの原MAP_EFF scriptは既検証Fと同じSHA。ゲージsignal2→次更新の数字→signal1→10更新とtask/queue消滅待ちという既存構造を保持。通常演出sceneは元D0/F0分岐後にあり、既存skip短経路を維持する。

## 限定変更

- 原計算のmiss flagsをhit0から区別し、実際に攻撃した側だけMISSを表示。防御/回避/不実施の反撃は追加表示しない。主攻撃で撃破時は反撃impactを抑止する既存規則を維持。
- MISSはFの3×5文字＋1px影を元数字atlasの白黒runから描く自作46行descriptor、45更新待ち。元CPU rendererとtaskを利用する。
- hit0は元数字rootで「0」を表示。旧zero専用rootへは進まず、ゲージは起動しない。
- 原SRW2 metadata782Bは旧SRW3と完全一致。数字palette16→13、ゲージ白3箇所FFBD→FFFFの15byte変更で、既検証F metadata SHA `97cf3ed6c712958f6ec3ed1126f54d04b218e93f7cbd5b5baa8b285b8893ab7b` に一致。F原EFFECTと第2次原EFFECTの17glyph全pixel・寸法・anchorも直接比較で完全一致。元texture pixelsは変更しない。

## 所有権・安全性

原captureの自然読込み/StoreImage/DrawSync完了、同世代・full CRC CPU snapshot、bank/root/receipt/actor/raw同一性、未分類結果fallback、active lease違反時quarantineを保持。新しいpalette正規化も元値と一致しなければ貸出前に拒否する。

MISSの644B descriptor全域を保存復元する。既存238B分は従来META、追加406Bはstate+4900の独立領域に置き、raw/receipt/header/queueを移動しない。stateは5376Bに拡張し、未使用の従来予約内のみ使用する。codeは未使用result_support予約をresult_displayに統合した12288B以内。capture/script/cache領域と非競合。cold initも同じ予約定義に追随する。

原描画の連結rowは登録countではなくnext indexとpacket残数で走査する。MISS46runを満たす原初期化と同じpacket capacity=64（46run以上）を貸出前に検査。元pool/queueは空の時だけ借り、全descriptor/CLUT/queue/pool/globalを元に戻してから原結果確定へ返す。

## 検証の区別

原本4parts SHA・ZIP CRC・CHD raw/overall SHA1、BOOT/MAP/SCENARIO SHAを照合。現repoからv2を再buildした媒体計画の全57変更sector hashは受入v2 manifestと完全一致。

`verify_preparation.py 原BOOT`、`verify_atlas.py 原EFFECT 原MAP_EFF` は原データを私的領域から読むだけで、Gitに原素材を含めない。`analysis/result-display/test_f_style.py` は emitted MIPS のMISS/zero/二側/撃破抑止/全descriptor復元/不正pointer・metadata拒否を検証する。既存回帰も実行する。

静的/モデル合格は実画面合格ではない。native描画calleeをstubにしたモデルを含む。8MiB DuckStation cold bootで通常/移動後/反撃、命中/MISS/hit0/防御/回避/撃破/連続戦闘、通常との混在を試用し、元資源・報酬・イベント・保存とFの実表示を確認する。旧版エミュレーターstateは流用しない。完成受入v2を保存する。v3は本人の動作確認報告あり。ただし個別ケースの実施一覧や網羅合格は未提示。

## 再現・回帰

- `python analysis/f-style-v3/verify_preparation.py /private/SLPS_024.06`
- `python analysis/f-style-v3/verify_atlas.py /private/EFFECT.BIN /private/MAP_EFF.BIN`
- `python analysis/f-style-v3/verify_chain.py /private/SLPS_024.06`
- `python analysis/f-style-v3/verify_f_pixels.py --f-effect /private/F_EFFECT.BIN --srw2-effect /private/EFFECT.BIN --out /private/pixels-report.json`
- `python analysis/result-display/test_f_style.py`
- `python analysis/result-display/test_native_display.py`

他の既存テストは従来どおり原BOOT等を引数または `SRW2_WORK_ROOT/private/identity/BOOT.bin` に与える。loader test は `--support implementation/loader`。全27 test moduleの結果はTESTS.json、原採用機能保全はPRESERVATION.jsonに保存。原ゲーム描画・CD/DMA/SDK呼出を全実行するものではない。

生成は従来 `implementation/build_core.py --boot … --map … --scenario … --title-revision v2 --out /private/新規出力`。`title-revision v2` は採用済タイトルを選ぶ値で、今回の戦闘表示v3番号とは別。今回も原BOOT入力が必須で、完成CHDから得た改造BOOTを渡さない。

