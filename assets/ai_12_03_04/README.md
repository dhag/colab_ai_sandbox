# ai_12_03_04（GPT-SoVITS）で使う声

| ファイル | 内容 | 使う教材 |
|---|---|---|
| `sample_a_jvnv_f1.wav` | 声の見本A（JVNV F1、女性） | 04A |
| `sample_b_jvnv_m1.wav` | 声の見本B（JVNV M1、男性）。見本Aと同じ文章 | 04A |
| `voice_data_jvnv_f1.zip` | 追加学習用のデータ（JVNV F1）。学習18本、見本1本、本物1本 | 04B |

## ZIPの形式
`texts.csv`（file, text, role）と、録音のWAVファイル。role は「学習」「見本」「本物」のどれか。付録04Cが作るZIPも同じ形です。

## 出典とライセンス
JVNV: A Corpus of Japanese Emotional Speech with Verbal Content and Nonverbal Expressions（Detai Xin, Junfeng Jiang, Shinnosuke Takamichi, Yuki Saito, Akiko Aizawa, Hiroshi Saruwatari）
https://sites.google.com/site/shinnosuketakamichi/research-topics/jvnv_corpus

[笑い声などを除いた版](https://huggingface.co/datasets/litagin/jvnv_corpus_v1_no_nv)から選び、1チャンネル・32,000 Hz に変換しました。ライセンスは [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.ja) です。
