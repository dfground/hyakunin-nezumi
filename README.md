# ひゃくにんねずみ(Androidアプリ)

百人一首の上の句と下の句を、6枚の札から取って覚えるゲームです。
ネット接続なしで動きます。成績は保存しません。

## ダウンロード

スマホやタブレットのブラウザで次のリンクを開くと、最新版のAPKをダウンロードできます。

https://github.com/dfground/hyakunin-nezumi/releases/latest/download/hyakunin-nezumi.apk

カメラでこのQRコードを読み取っても、同じリンクが開きます。

<img src="docs/latest-apk-qr.png" width="240" alt="最新版APKのQRコード">

## 署名鍵

Settings > Secrets and variables > Actions に次の2つを登録します。登録するまで、mainの最新版APKは作られません。

- `SIGNING_KEYSTORE_BASE64`: keystoreファイルをbase64にした文字列
- `SIGNING_STORE_PASSWORD`

仕様は [CLAUDE.md](CLAUDE.md) にあります。
