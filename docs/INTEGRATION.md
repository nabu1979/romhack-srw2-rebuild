# 初回v1統合の履歴（2026-10-25）

本書はv1の固定再現記録。現行v3は[再現方法](REPRODUCING.md)と[本人確認](VALIDATION.md)を参照。旧版の正式採用は[完成v2](CANDIDATE_V2.md)。v2は本人の試した範囲で全正常・完成品受領済み。本書のhash・既定build手順・未収録記述はv1時点の履歴で、現在の残実装ではない。v2は `--title-revision v2` で再現する。

本記録は静的・モデル・媒体検証であり、エミュレーターのゲーム実動合格ではない。

## 統合したもの

- 原プロローグ8ナレーション分岐の除外、mode10限定R1最大6更新（通常速度・描画1回・既存skipを保全）。
- MAP背景を使うタイトル、音声抑止、hold/fade短縮。全33描画jobsは残す。
- 正規開始確認の□から原計算を1回実行、ordinary分類だけ原D0短経路へ。原共有後処理・結果確定を維持し、原CPU数字・HPゲージscriptを所有権付きで表示。
- 自然ロードの同世代metadataと原CPU scriptを追加RAMへ保全。原stagingの寿命に依存しない。
- 音楽rawの同一再要求を元lowRAMへコピー。画像/SPU/SDK経路は元処理。限定MAP索引はroot時ACT/VALIDを無効化しloader GENを保持、cold initは別処理。

## 未収録・未確認

v1時点では英語タイトルの選別削除は未収録だった。後続v2で英語専用描画とタイトル終了暗転の除去を収録した。MAP兵器cut-inとタイトル人物cut-inは本作にないとの本人訂正により対象なし。関連調査・実装は停止し原処理を保持する。会話枠、精神・バランス、画像cache、APK/PortMasterは対象外。

回復、代替対象、特殊result・未分類flags、未捕捉/世代不整合等は元アニメへ戻す。原計算・確定の保持は全技能の動作検証を意味しない。省略sceneの全nested副作用、全MAP、表示glyph/タイミング、非同期実動は未検証。通常/移動後/反撃、通常とskip混在、連続skip、消費・HP・イベント・保存を本人試用で優先する。8 MiB設定でcold bootし、旧版stateを流用しない。

## 最小差分・監査

独立レビューで音楽共有store入口のhook位置、SDK補助busy、HP unpackの発見flag ORを発見し修正した。HPの追加guardはowner/table/ID安定と既set bitを確認する読み取りのみで、ゲームflagを巻き戻さない。FF引数では別scratch-writing helperへ到達しないことも確認。

原BOOT全SHA、hook preimage、HP閉包、最終タイトルBOOTの許可SHAを別々に照合。追加code64 KiBと全データ予約は非競合。47 direct-target候補にhook第二語入口はなく、既知のdata誤decode1件以外は先頭入口。計算indirect jump全体の証明ではない。

統合後にcontrol104、input88、lifecycle49、handoff、index root7、capture59+6、private script CRC/世代、HP guard17、runtime initのモデルを再実行しPASS。renderer native呼出はstubを含む。独立境界20ケース、原D0/F0命令2ケース、原callback等価64ケース、MAP flag18ケースも別途PASS。

[計算/確定](reviews/BATTLE_CALC_COMMIT.md)、[HP到達性](reviews/BATTLE_TRANSITIVE_HP.md)、[表示binding](reviews/HP_DISPLAY.md)、[捕捉寿命](reviews/CAPTURE_LIFETIME.md)、[HP所有権](reviews/HP_OWNERSHIP.md)を参照。これら文書のscratch pathは監査時の所在地で、repo内はanalysis/implementation/toolsへ移送した。過去時点のTODOは後続解決記録と合わせて読む。

## 再現

`implementation/build_core.py --boot 原BOOT --map 原MAP_EFF --scenario 原2_SCE --out 新規private配下` で統合する。原本は既知hashと非alias regular file必須。出力は新規のみ、元媒体を書き換えない。BUILDは全Python source SHA、領域、patch、final artifact SHAを記録する。

`implementation/media/plan_media.py`でsplit原trackとBUILD全hashから計画を生成し、`apply_media.py`へ計画全hashも渡す。57sectorだけ変更：原file差分と新wrapper/core、SYSTEM.CNF/root。逆復元・元原本全hash・音声不変・最終parity例外保存を検証する。新内部BOOT名はSRW2MOD.EXE、coreはSKIP.BIN。他作の識別子を使わない。

BUILD SHA256: `fc67316d28b4f4539db76d6d838177fe9824fc16ad131487170c33d96bbddb18`

CORE SHA256: `5912835b69f2a7c122c9a1807c9e09830c85c76626c200a10e7be062e0191aae`

WRAP SHA256: `a43b00cfa597d85892d94d1f895185b8bde6ab87e19a03fcc059b7e07b7b5704`

配布/CHD検証の最新状態はREADMEと成果記録で別に追記する。ROM/BOOT/生成code/媒体はGitへ含めない。

