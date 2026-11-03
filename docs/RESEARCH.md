# 研究成果と根拠

現在の結論から、詳細な解析・ソース・機械検証へ進む索引。実装アドレスは第2次の原版に対するもの。他作品の成功は本作の保証にしない。

## 戦闘準備とF方式表示

- **準備順序の変更は不要**：原SRW2はBGM要求→queue完了待ち→確認UI→入力。取消・再選択・同曲継続を保全。[準備解析](../analysis/f-style-v3/PREPARATION_AUDIT.md)／[機械照合](../analysis/f-style-v3/PREPARATION_AUDIT.json)。
- **数字とHPゲージの同期を保持**：元MAP_EFF scriptとFの同一性、signal2→次更新の数字→signal1、消滅待ちを利用。[v3仕様](../analysis/f-style-v3/README.md)／[連鎖監査](../analysis/f-style-v3/CHAIN_AUDIT.json)。
- **MISSと命中0を区別**：MISSは元数字atlas由来の白黒runと自作文字descriptor。hit0は数字root。片側不実施・撃破後反撃を誤表示しない。[表示ソース](../analysis/result-display/native_display.py)／[モデル試験](../analysis/result-display/test_f_style.py)。
- **外観差分を限定**：palette16→13と白3箇所の計15byte正規化でF metadataと一致。17glyphのpixel/寸法/anchorも直接一致。[atlas照合](../analysis/f-style-v3/ATLAS_AUDIT.json)／[pixel照合](../analysis/f-style-v3/F_PIXELS_AUDIT.json)。

## 計算・描画資源の安全性

原計算は1回、原共有後処理・結果確定へ復帰。ordinary条件外は原演出へfallback。捕捉は自然ロード完了・世代・CRC・原領域同一性を要し、貸出中の所有権違反はquarantineする。

- [計算と確定の接続](reviews/BATTLE_CALC_COMMIT.md)
- [HPの推移的到達性](reviews/BATTLE_TRANSITIVE_HP.md)と[HP所有権](reviews/HP_OWNERSHIP.md)：unit-unpackの発見flag ORを把握し、既set bit確認で冪等な場合だけ許可。ゲームflagを巻き戻さない。
- [表示binding](reviews/HP_DISPLAY.md)と[捕捉寿命](reviews/CAPTURE_LIFETIME.md)：元staging寿命に依存せず、private CPU snapshotと完全復元を使う。
- [v3独立表示レビュー](../analysis/f-style-v3/INDEPENDENT_DISPLAY_REVIEW.json)：descriptor全域・packet capacity等。

## 採用済み演出・読込み

- [プロローグ・タイトル](../analysis/presentation/README.md)：mode10限定R1早送り、8音声分岐除外、MAP背景維持。 [英語専用描画の同定](../analysis/presentation/ENGLISH_TITLE_V2.md)／[終了暗転の除去](../analysis/presentation/TITLE_EXIT_V2.md)。共有jobの一律削除はしない。
- [音楽raw cache](../analysis/music-cache/README.md)：正常完了した不変bytesだけ再利用し、元lowRAM宛先へ戻す。shared-store入口を壊す旧hookを撤回し、queueとSDK補助busyを検査。SPUや画像経路は変更しない。
- [限定MAP索引](../analysis/map-start-index/README.md)：認証したroot内の3索引のみ再利用。rootでACT/VALIDを無効化しGENを維持。全画像cacheではない。
- [loader](../implementation/loader/README.md)／[媒体writer](../implementation/media/README.md)：原版hash・全preimage・非競合・原本不変を守る。

## 判断上の注意

タイトル人物cut-in・MAP兵器cut-inは本人の訂正により対象なし。似たjobの存在だけで演出を推定しない。英語表示は後に第2次固有の経路で同定した。NEW固有の確認枠先行表示問題は本作へ持ち込まない。

旧版の詳細な数値・hash・試験結果は[初回統合](INTEGRATION.md)、[v1](CANDIDATE_V1.md)、[v2](CANDIDATE_V2.md)に保持。[参照作の固定revision](PORTING_PLAN.md)は初期研究の出典であり、他repoの現在の状態を表すものではない。
