# kohei-news-feed

kohei-newsアプリ用のニュースJSON置き場です。

- 置くのはニュースの見出しとリンクだけ
- それ以外（認証情報・個人情報など）は置かない

アプリは次のURLを読みます。
`https://raw.githubusercontent.com/kouhei1236/kohei-news-feed/main/news.json`

## ファイル

- `news.json` … アプリが読むニュース本体
- `update_feed.py` … ニュースまとめのルーティンが1回分を news.json にまとめるスクリプト

朝夜（8:22・21:22 JST ごろ）に Claude Duet のルーティンが更新します。

## 更新のしかた（ルーティン用）

1. リポジトリ直下に `incoming.json` を書く
   - `categories`: `[{"key","label","icon"}]`（「すべて」はアプリが自分で足すので入れない）
   - `items`: `[{"title","url","source","category","publishedAt","summary"}]`
     - `url` は https の記事ページ
     - `category` は categories の key のどれか
     - `publishedAt` は日本時間で末尾 `+09:00`（例 `2026-12-11T07:30:00+09:00`）
     - `summary` はなくてもよい
2. `python3 update_feed.py incoming.json`
   - URLから決まる `id` を付ける（既読・お気に入りが引き継がれる）
   - 前の回の記事を3日分残してまとめ、新しい順に最大500件
   - https でない・話題が不明・見出しがない記事は外す
   - 終わると incoming.json は消える
3. `news.json` だけを commit して `main` に push

履歴は git に残ります。

## news.json の形

```json
{
  "version": 1,
  "generatedAt": "2026-12-11T08:22:00+09:00",
  "categories": [{ "key": "top", "label": "主要", "icon": "🗞️" }],
  "count": 1,
  "items": [
    {
      "id": "f:c4ed1c218d14a0f1",
      "title": "見出し",
      "url": "https://...",
      "source": "共同通信",
      "category": "top",
      "publishedAt": "2026-12-11T07:30:00+09:00",
      "collectedAt": "2026-12-11T08:22:00+09:00",
      "summary": "一行要約（省略可）"
    }
  ]
}
```

`categories` を変えるとアプリのタブも変わります（アプリの作り直しは不要）。
