# SRW2原版の識別・媒体所有範囲

2026-10-25。本人の開始指示後に原CHDを読取専用で検証。ゲーム実動を確認したものではない。

## 入力と工具

[入力4parts・ZIP CRC・CHD SHA256](INPUTS.md)を確認済み。CHD raw SHA1 `1ea12b6cfa547b2f6d1b1a03dfd46272d8227495`、overall SHA1 `dcf7eea9b2b0db065f84ff817fb1c48fdfc36bd7` のchdman verifyはいずれも成功。

本人の工具利用承認はmessage `1792955590.728839`。Debian公式の[工具配布情報](https://packages.debian.org/trixie/amd64/mame-tools/download)と[依存ライブラリ配布情報](https://packages.debian.org/trixie/amd64/libutf8proc3/download)を照合してworkspace内だけへ展開。
- mame-tools 0.276+dfsg.1-1+deb13u1 amd64: SHA256 `94df5413aaa598c973b914ef07541104006d14002d153ab8d3a3c18c70e9ac02`
- libutf8proc3 2.9.0-1+b2 amd64: SHA256 `d26d6916c35a74bc6a0d51e6efef222c3c096405a8fb65a229fd33ebad3ad500`
- 全system設定は不変更。前の取得拒否後、本人承認を得てから再試行した。

## 展開した媒体

- Track 1: MODE2/2352、232,520 sectors、546,887,040 bytes、SHA256 `010e981ab2a1df3e44dce47d22193431035fffb6cb9a4f70e337f856f4569ba9`。
- Track 2: AUDIO、13,650 sectors、32,104,800 bytes、SHA256 `2fbf5a94ffc8b475741529c4a95d580c937ca37db31db227e0d6c7a917a1e95f`。
- 元抽出CUEは結合BINを参照し、Track 2 INDEX00=51:40:20 / INDEX01=51:42:20。150sector pregapを含む。分離BIN使用時はCUE表現を別途正しく導出し、元CUEを上書きしない。
- 結合BIN: 246,170 sectors、SHA256 `3601dccdd35b8b44e6567ddac9081269ba05ba5cc0738378d2d39720697b580d`。
- ISO volume: `SLPS_02406`、246,170 blocks。Track1長と同一ではなく、NULL.DA音声領域を含む。volume末尾までを空きdataと解釈しない。

## 原BOOT

SYSTEM.CNFのBOOTは `SLPS_024.06`。PS-X EXE署名・ISO record・headerを照合。
- SHA256: `da592e34cdfb8e254f2cb5f89aef9063a194cbeab6395c29278ffa21dae84928`
- file 1,228,800 bytes、load `0x80010000`、load size `0x12b800`、entry `0x80053bc8`、stack `0x801ffff0`。
- header BSS/stack-size欄は0。ロード本体終端は `0x8013b800`。
- EXのentry/load-sizeとは異なる。品番やファイル名のJP表記だけで地域・改訂版の互換性を保証しない。

ISOはSECONDディレクトリを含む25項目。SECOND/2_SCE.BINは417,708B、SECOND/MAP_EFF.BINは53,893B、F_BGM.BINは15,893,336B。似たファイル構成でも原処理の同一性は意味しない。

## 新領域候補と保全境界

全ISO file extentを列挙したdata最終占有終端は232370 exclusive。232370..232519の150sectorはsubheader/user payloadが0。うち232370..232518は同期/アドレス/再計算EDC/ECCを確認、最後の232519はparity例外としてそのまま保全する。まだ領域割当や書込みはしていない。

root directory sector22には650Bの余白がある。将来の内部起動名は他作と識別が衝突しない `SRW2MOD.EXE` を候補とし、SYSTEM.CNFとISO entry両方の整合を検証して採用する。既存filesのLBA、音声、pregap、最終例外sectorは保全する。

## 限界

CHD verify・ZIP CRCはゲームの正常動作や全data sectorのEDC/ECC正常を意味しない。全campaign・特殊技能・音声再生・セーブ互換性は未確認。BOOTやMAP script等の原データは私的領域のみで、Gitには集約識別値と自作sourceだけを保存する。
