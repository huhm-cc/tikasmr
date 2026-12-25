# TikASMR

500 種可以在瀏覽器裡捏、壓碎、扭轉、輕敲的助眠小物。免費，沒有廣告，不用登入。

https://tikasmr.huhm.cc

| 分類 | 數量 | 玩法 |
| --- | --- | --- |
| 捏捏 | 100 | 按住會凹陷，放開依材質慢慢回彈或晃動 |
| 脆皮捏捏 | 100 | 外殼預先切成碎片，壓下去會裂開、掉落，可以重新裹上 |
| 磨砂 Tangle | 100 | 封閉的關節鏈，拉任一節都會整圈連動 |
| 玻璃 Tangle | 100 | 同上，玻璃材質，多款有內含物 |
| 助眠小物 | 100 | 刷子、頌缽、鍵盤、史萊姆、剪刀等，各有自己的動作 |

## 結構

- `blender/` 在 Blender 裡用 Python 建模：造型、材質、烘焙環境光遮蔽、Cycles 縮圖、GLB 匯出
- `tools/pack.mjs` 壓縮模型與縮圖，產生 `src/catalog.json`
- `src/` 網站。Three.js 負責畫面，`voices.js` 決定每件物品用哪些錄音、`audio.js` 負責播放
- `tools/sounds.py` 把原始錄音切成一次次的動作，輸出成 `public/s/*.mp3`

## 開發

```sh
npm install
npm run dev
```

重建模型（需要 Python 3.13）：

```sh
pip install bpy scipy pillow
blender/run.sh "squish crispy frost glass asmr"
(cd blender && python3 views.py)
(cd tools && npm install && node pack.mjs)
```

重建後把 `package.json` 的版本號加一，瀏覽器才會抓新的模型。

## 聲音來源

所有聲音都是錄音檔，程式不產生聲音。逐檔來源列在 `tools/sound-sources.json`。

- [OpenGameArt](https://opengameart.org) 的 CC0 錄音，經由 [zuujis-cc0](https://github.com/zuujis-cc0) 鏡像取得
- [ESC-50](https://github.com/karolpiczak/ESC-50) 裡標示為 CC0 的 [Freesound](https://freesound.org) 片段
- [Kenney](https://kenney.nl) 的 CC0 音效
- 樂器：FluidR3 GM，經由 [midi-js-soundfonts](https://github.com/gleitz/midi-js-soundfonts)，[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/us/)，剪輯並調整過音量

## 部署

Cloudflare 連結這個 repo，建置指令 `npm run build`，輸出目錄 `dist`。推到 `main` 就會自動更新。
