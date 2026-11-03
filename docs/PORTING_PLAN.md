# SRW3・EXからの適用計画（実施記録）

本書は2026-10-25の初期研究で固定した参照基準。現行v3は[研究成果](RESEARCH.md)を参照。v2は完成品受領済み。[正式採用と本人確認範囲](CANDIDATE_V2.md)を正とし、以下の工程は残作業ではなく実施時の計画・根拠を保持する。

2026-10-25に各repoの最新mainと下記文書を読み直した。先行作を更新する作業ではない。

## 固定した参照基準

- SRW3 main: `278fb649ff8414b6a9d85a846afee503c8173ef1`
  - [README](https://github.com/nabu1979/romhack-srw3-rebuild/blob/278fb649ff8414b6a9d85a846afee503c8173ef1/README.md)
  - [現行範囲](https://github.com/nabu1979/romhack-srw3-rebuild/blob/278fb649ff8414b6a9d85a846afee503c8173ef1/requirements/CURRENT_SCOPE.md)
- EX main: `3f00ad7e1e9416b88ebb452fff65c6ea9dbe7c8a`
  - [README](https://github.com/nabu1979/romhack-srwex-rebuild/blob/3f00ad7e1e9416b88ebb452fff65c6ea9dbe7c8a/README.md)
  - [現行範囲](https://github.com/nabu1979/romhack-srwex-rebuild/blob/3f00ad7e1e9416b88ebb452fff65c6ea9dbe7c8a/requirements/CURRENT_SCOPE.md)
  - [v7統合候補](https://github.com/nabu1979/romhack-srwex-rebuild/blob/3f00ad7e1e9416b88ebb452fff65c6ea9dbe7c8a/docs/CANDIDATE_V7.md)
  - [実記録と失敗原因](https://github.com/nabu1979/romhack-srwex-rebuild/blob/3f00ad7e1e9416b88ebb452fff65c6ea9dbe7c8a/docs/SKIP_RUNTIME_FINDINGS.md)
  - [v6 script寿命修正](https://github.com/nabu1979/romhack-srwex-rebuild/blob/3f00ad7e1e9416b88ebb452fff65c6ea9dbe7c8a/docs/CANDIDATE_V6.md)

## 成果と適用限界

SRW3は本人確認範囲で正常動作・戦闘skip成功として同一CHDを完成固定した。音楽rawだけをキャッシュし画像は元処理へ戻している。会話枠・カイの精神置換はSRW3固有であり、共通化しない。

当時参照したEXのREADMEはv6の本人skip成功を記録している。古いv6作成時文書の「実動未確認」は当時の記録であり、最新状態と混同しない。v7は人物タイトル抑止・fade短縮・限定索引再利用を統合し、静的・媒体検証を完了したが、参照repoの記録時点ではゲーム実動未確認だった。その後、本人はSlack EX thread `1792895020.585919` のmessage `1792927186.774089` で「正常に動作した。嬉しい」、`1792927259.681739` で「うん。もうcandidateではないね」と報告した。v7は本人の試した範囲で正常と扱い、全MAP・全技能を検証済みとはしない。名称変更案は未確定で、改名や再配布の指示とは扱わない。EXには英語タイトルがないとの現行要件があり、SRW2にも存在するとは推定しない。

EXで重要だったのは、原処理が自然にロードしたCPU用scriptとmetadataが後で上書きされる点。登録bank、必要行と連鎖閉包、世代、捕捉時点、貸出・退役・復元の所有権を個別に立証した。拒否時の記録と後刻のRAMを同一視せず、CRC/guardを外すだけで「修正」にしなかった。この調査方法は継承するが、bank3・21行・MAP_EFFの配置やアドレスはSRW2の事実ではない。

当時参照したSRW3 mainには次回出力時の内部起動名をSRW3MOD.EXEへ変更する要件もある（完成媒体は未変更）。SRW2でも将来wrapperを導入する場合は他作と衝突しない内部名を決め、SYSTEM.CNFとISO entry、エミュレーター識別を照合する。初回統合ではSRW2MOD.EXEとSKIP.BINを採用し、原版を上書きしない。

## 実行工程（開始指示受領済み）

1. **入力識別**：Drive入力の存在・版・サイズ・hash、ZIP CRC、track/CUE/BOOT/volumeを確認。ファイル名だけで版を断定しない。原版は不変で保持。
2. **SRW2原処理調査**：演出の有無、入力受付、VM、結果確定、技能・特殊効果、描画metadata/scriptの寿命、読込み先と世代を記録。SRW3/EXのpatch offsetを転記しない。
3. **小さな独立変更**：プロローグ/タイトル/戦闘skip/音楽raw/索引を別々に設計。各hookの元命令、非競合、復帰経路、未対応分類を明記。
4. **統合と媒体検証**：差分監査、hash、CHD verify、track再展開全byte一致、逆復元、音声pregap等を入力構造に応じて確認。初回BIN媒体で差分・逆復元・原本/音声不変を確認。CHD工程と実動は別記録。
5. **本人試用**：8 MiB環境、cold boot、比較基準を明示。静的合格と実動成功を分離し、問題時は正確な版・再現操作・世代に基づいて診断する。

本人message `1792954803.583889` の開始指示で文書整備停止を解除した。入力検証から実装・配布へ進み、v2完成受領まで完了した。EX最終採用は [e6d8a371 README](https://github.com/nabu1979/romhack-srwex-rebuild/blob/e6d8a371f3387f980c18051faa42722708fa0c6d/README.md) を再確認。旧部品文書の未導入記述ではなく現runtime source・最終採用記録を照合する。


## 初回統合への反映

[統合記録](INTEGRATION.md)のordinary限定skipと演出・cacheを初回候補へ収録。初回時点では英語タイトルを推測改修しなかった。その後の本人実表示報告と第2次固有の表示job解析を受け、v2で英語専用描画とタイトル終了暗転だけを除去した。MAP兵器cut-inとタイトル人物cut-inは本作にないため対象なし、関連調査・実装は停止。特別な技能分類を広げず、未対応は原経路へ戻す。v2は本人の試した範囲で全正常・完成品受領済み。全campaign・全技能の網羅検証を意味しない。

