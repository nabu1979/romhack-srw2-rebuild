# SRW2 戦闘準備順：変更不要

原版 BOOT SHA256 `da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928` を直接照合。元の共通経路は `11CDD:60/06`（選曲/準備）→`11CDF:60/05`（完了待ち）→`11D16:53/00/0A`（数値確認 UI）→自軍 `11DCA:52/00` / 敵 `11D55:51/01`。F の既知の原版解析に記録された順序と同じであり、移設しない。

`60/05` は `800DB698`、queue `80155869` が非ゼロなら戻り値 0。VM `8006944C` は 0 を受けると `8006969C` へ yield し、次の script command へ進めない。原命令を小型 MIPS model で queue 0..255 全値実行し、0 のときだけ `6001`、他は 0、write/load hazard なし。

`60/06` の `800DB978..DB990` は現曲 ID `80155868` と選曲 ID が一致し、state `8015586B==81` なら五つの準備 request を発行しない。原命令の同曲 ready / 別曲 ready / 同曲非readyの4条件を限定モデルで照合した。音楽 cache の低 RAM 宛先・元 SDK/SPU 経路を変更する理由はない。

取消は `11DDD:60/0F` → `11DDF:60/05` 後に元選択 `11BCF` へ戻る。敵再選択は `11D80` の数値 UI 再生成と `11D45` の menu loop を保持。通常演出 scene `18114` は計算後の D0/F0 分岐の通常側だけで呼ばれる（開始に60/05、70系演出）。既存短絡は `11E64` へ合流し、この呼出を通らない。全 nested load の意味分類や実画面試験をしたものではない。

今回の直接実証は SRW2 原版。F 順序は既存の SRW3 `f-style-unification/PREPARATION_VERIFICATION.json` と F 原版 hash を参照した。F 原版再実行・全フレーム比較は未実施。NEW 固有の枠先行・raster 再生成対策を追加する根拠はない。

再現：`python private/srw2-v3/verify_preparation_audit.py`。集約機械可読情報は同じ場所の `PREPARATION_AUDIT.json`。ゲーム bytes は成果物に含めない。
