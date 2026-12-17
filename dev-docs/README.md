# dev-docs

開発者向けメモ置き場（エンドユーザー向けは `docs/`）。

- `PROJECT_TODO.md` — タスク台帳（必要になったら作成）。「進行中（優先度つき）」と「確定済みの判断（再調査しない）」の2部構成。複数セッションにまたがる計画はここに書き、終わったら消す（セッションだけに置くと中断で失う）
- 調査・実験の結果は既存ドキュメントに1行で追記し、ファイルを乱立させない
- 再現手順はスクリプト側に残す
- `HARVEST_LOG.md` — テンプレートへ戻した資産の記録（採用/不採用と理由）。`harvest` スキルが追記する

## 実験結果（2026-12-13、再現: `uv run python -m your_package build <world>` → `godot/worlds/` へコピー → `--import`）

- スクリプト生成 + Poly Haven の CC0 スキャン素材（forest）: 目線の高さはゲーム画面として通用、俯瞰は CG。5,200 万三角形でも Godot 4.7.2 で約 63 FPS（RTX 3060 Ti、1280x720）
- スクリプトだけで作った建物・家具（desert_village / scifi_interior）: 形は成立するが表面がのっぺりする。質感は生成できない
- Blender のライトは glTF 出力を `COMPAT` にしないと Godot で約 1000 倍に白飛びする
- 開始位置は世界定義に持たせ `PlayerStart` として glb に出す（原点レイキャストは屋根の上に立つ）
- 線画表示（`--style=pen|neon|wire`）: スクリプト生成の2世界は線画として成立し、のっぺりが弱点でなくなる。スキャン素材の森は葉が黒く潰れる
- 無料キットの部品を並べるだけの世界（scifi_kit = Quaternius Modular SciFi MegaKit、desert_kit = Imersa 無料枠 + Anker）は、ゼロから自作した版より明らかに良い。スクリプトの仕事は配置・地形・空と光だけにする
- 無料キットで足りないもの: SF の家具（机・椅子・棚）、砂漠の内装・モジュール式の壁と屋根・人物・家畜・生活感のある小物
- 無料の 3D 生成 AI: ローカルの Hunyuan3D-2mini は VRAM 8GB で動く（1個 約21秒、ピーク 4.3GB）が、出力は無地・未間引きのメッシュのみ。椅子と樽の形は使える、建物と SF の制御卓は使えない
- テクスチャ付き生成はローカルで通る: 足りなかったのは MSVC ではなく CUDA の `nvcc`。NVIDIA 公式 redist zip 12.4.1 を `.cache/ai3d/cuda-home` に展開し、VS 2019 BuildTools 14.29 でビルド（システムへのインストール不要）。Hunyuan3D-2 paint turbo で 1 個 28〜258 秒、VRAM 予約 6.3GB、1 万三角形 + 2048px
- AI 生成の椅子と机は既製キット（scifi_kit）の中に置いて馴染む。樽は入力画像の瓶が形に焼き込まれる。匿名のホスト型デモは 1 日 2 枚で枠切れ、TRELLIS.2 は VRAM 24GB 以上を要求
- 近未来都市（neo_city、夜のネオン街）: 道路の線と店舗正面は Quaternius Downtown、外壁は ambientCG の夜景 Facade（Emission 付き）、小物は Poly Haven。61 万三角形 / 57.6MB / Godot 170〜181 FPS。無料で見つからず自作したもの: ネオン看板、箱ビル本体。無いもの: 未来的な形のビル、車両、ホログラム、歩行者
- neo_city は不合格（所有者判定）: 外壁写真を貼った箱ビルは目線で不自然。ambientCG の夜景 Facade 9 種中 7 種がレンガ調か落書き風の窓で、現代的なガラスと金属の外壁が無い
- プロの作り方の検証（facade_study、昼の街路 3 棟）: 寸法格子のキット + 奥行きの層 + 面取り + 共通素材 + 汚れデカール + 小物で、箱ビルより大幅に自然になる。105 万三角形 / 138.6MB / Godot 240 FPS。効いた順: 窓の奥行きと面取り、街路樹の影、店内が見えるガラス、汚れ、路面標示。弱点: 葉がカード状、Godot は照り返しが無く日陰が沈む
- AI 生成の街路小物 12 種（各 6 千〜2 万三角形、1 個 約 45 秒）: 自販機・室外機・コーン・壁付け灯・通い箱・プランターは 2〜3m でも持つ。セダンは 5m 以上で自然。バンは全長が実車の半分で不採用。入力画像の当たり外れが大きい（セダンは 7 枚試行）
- `KitLibrary` は材質名の `.001` を取って共有するので、材質名が同じ別 GLB（AI 生成物は全部 `Material_0`）は `unique_materials=True` が必須。無いと全部が 1 つ目のテクスチャになる
- `lighting.brightest_direction` は方位が 180 度ずれている疑い（facade_study 側だけ補正済み、旧世界は未検証）
- 世界別のビューア設定は `WorldSetup.viewer_env` → `<world>_env.json`（glow / SSR / fog）。無ければ従来どおり
- アセットのライセンス: Imersa は再配布不可、Quaternius は 2026-08-28 から独自ライセンス（再配布不可）。`.cache/` と `godot/worlds/` の外に置かない
- 未解決: desert_village の自動撮影が一度だけ終了しなくなった（再現せず）。`class_name` 追加後に `--import` を省くと parse error で同じ症状になる

## UE5 比較（2026-12-13、UE 5.9 / RTX 3060 Ti / 1920x1080 垂直同期なし、再現: `.scratch/ue/import.sh` → `capture.sh` / `fps.sh`、Godot は `.scratch/godot/poses.sh [sdfgi]`、手順は `.scratch/handoff/ue5-compare.md`）

- 同じ GLB を UE5 Lumen / Godot / Godot SDFGI で同じ 6 視点から撮ると見た目は同じ水準。UE5 は影の質が Cycles に最も近いが、屋外が青く、ロビーに日光が入らない（取り込み側の未解決）
- FPS（street / walk）: UE5 Lumen 59 / 50、Godot 144 / 116、Godot SDFGI 113 / 98。以前の Godot「240 FPS」は垂直同期の上限値で実測ではなかった
- 発光メッシュはリアルタイムでは照明にならない（Lumen で発光 300 倍でも室内平均 36→64）。パネル位置に実ライトを置く（`panel_lamps.py`、GLB に 101 灯、Cycles には影響させない）
- 葉を alpha BLEND で書き出すと UE5 では影が落ちない。MASK で書き出す（`tree_lod.py`）
- 部屋を床・壁・天井の板に分割しても Lumen の見た目は変わらず、ノード 283→784 で両エンジンとも遅くなった（差し戻し候補）
- 木 20 本と車 3 台だけ Epic 素材（Megaplants イチョウ / City Sample Vehicles）に替えると UE5 の街路は明確に本物寄りになる。FPS は 59→43 / 50→40。次の弱点は建物と地面
- City Sample `Small_City_LVL` はこの PC で 33〜35 FPS（TSR 100%、HWRT Lumen、群衆と交通あり、ゲームスレッド律速、VRAM 約 6.0GB、空き RAM 3〜4GB）。外付け SSD からの読み込みに 17〜20 分
- Epic の素材は UE 専用。`ue/FacadeCompare/Content/`（git 対象外）と `D:\UnrealProjects\` の外に出さない。Godot / Blender / GLB へ書き出さない
- 未解決: Godot の歩行確認は窓が最前面にないと止まる（`Input.mouse_mode = CAPTURED`）。UE5 で通い箱が緑になる（素材の取り違えの疑い）

## 方針転換と整理（2026-12-14）
- リアル路線（UE5 + City Sample、facade_study / neo_city / forest / desert_village / scifi_interior）は PC 買い替えまで保留。以後はローポリで複数の世界を違和感なく作れるかを試す
- リアル路線専用のコード（世界 5 つ、専用モジュール 60、`ue/`、対応テスト 10）は削除済み。復元はタグ `realistic-route-final`（5f744ec）から。再開手順は `.scratch/handoff/ue5-*.md` と `facade-study.md`
- 残した世界は `desert_kit` / `scifi_kit` / `scifi_furniture`。ローポリで再利用する見込みの `city_layout` / `street_plan` / `scatter` / `mesh_kit` / `simple_materials` は残した
- City Sample の部品（組み上がった建物 `BPP_*` 約 89 棟、道路 56 種、小物、車 15 種）は新規レベルに自分の配置で置ける。試し置きは 83〜92 FPS（建物 3 棟、群衆なし）。街区 `Block01` は地面の配置計画までで中断
- ライセンス（2026-12-14 調査）: Fab の City Sample / City Sample Vehicles は標準ライセンス表示で「AI での使用を許可: Yes」、UE 専用の表示は確認できず。Fab EULA 本文は未確認（ページが JS 描画）なので、確認できるまで UE の外に出さない・AI の入力に使わない扱いを続ける
- Hunyuan3D は形状が `2mini`、テクスチャが `paint-v2-0-turbo`。`hf/hub/models--tencent--Hunyuan3D-2`（18GB）はテクスチャ用で使用中。通常版の形状モデルは未取得
- lowpoly_city (昼のローポリ都市, Kenney commercial/roads/car-kit + suburban 樹木 + KayKit 小物): 全 Kenney 部品を x8、車 x1.45 に統一し歩行者視点 5 枚を Godot `--poses` で撮影 (GPU 約 2.3ms/枚、三角形 31 万、GLB 4.4MB)。desert_kit と並べた比較は `.scratch/cmp/lowpoly_sheet1.png`。
- Godot 共通の見た目 (SSAO 強め・薄い霧・コントラスト/彩度・太陽の柔らかい影) は `sky_setup.gd` / `world_loader.gd` に一本化し desert_kit にも適用。procedural_sky 既定を air 1.0 / aerosol 0.15 に変更 (空が青くなる)。
- 2026-12-14 fantasy_village (Kenney fantasy-town/nature/survival + mini-characters、昼): 部品キット (壁・屋根) をコードで積む7型、26軒+小物102+木/草花/岩2972+人10、65万tri・GLB 15.8MB、GPU 2.3-3.4ms (1920x1080)。縮尺は壁1.0=2.4m (人0.7→1.7m、戸口約1.9m)。3世界の比較は `.scratch/cmp/lowpoly_sheet2.png`: 村は赤茶+青灰の彩度が都市/砂漠より高く、人物(2頭身)が唯一のキャラとして浮く。

- 2026-12-14 世界の統一(sheet3): 都市18人+店先13(庇/看板/ショーウィンドウ)+建物の色違い、砂漠12人+奥の建物列/端の建物+布/敷物+地面(轍/敷石/足元影)+壁色5段。人は `person.py`/`city_people.py`/`desert_people.py`。シート `.scratch/cmp/lowpoly_sheet3_s.png`。

- 2026-12-14 コード生成素材 (`bl/coded/`, `uv run python -m your_package coded wafuu`): AI が Blender の基本形コードで組む方式を仕組み化 (純関数の自動検査 + GLB + 確認用シート)。和風 31 素材 (建物9/構造物7/小物11/植物4) が全て検査合格、見た目は 22 合格・8 少し手直し・1 要手直し (sakura、淡桃色が色見本に無い)。引き継ぎ `.scratch/handoff/coded-assets.md`。

- wafuu_town (2026-12-14): `wafuu` 31 素材 + mini-characters 人のみで 和風の町を組み、歩行者視点 5 枚と `.scratch/cmp/lowpoly_sheet4.png` で 既存 3 世界と比較。一目で和風と分かり、素材の追加なしで世界として成立 (建物22/構造物68/小物53/植物542/人15、336k tris、GLB 11MB、GPU 2.2ms)。弱点は 建物の種類の少なさ・建物裏面が無地・人の頭が大きく建物と縮尺が噛まない点。

- 2026-12-14 自動化3点: `bl/pose_picker.py` (撮影位置の自動選定、人・視線・3m 規則)、`coded/check.py` の `check_sides` (建物の4側面が無地でないこと)、`bl/water_surface.py` (川/池の3段の水面)。手順は `.scratch/handoff/new-theme-procedure.md`。
- 2026-12-14 neocity (近未来都市) の coded 素材 39 個 (building 6 / tower 6 / structure 6 / vehicle 7 / prop 11 / plant 3) を自動検査 全合格 (手順書どおり、初回 FAIL 10 件を 1-2 周で修正)。共通の仕組みに tower・vehicle 種、色 11 個、パレット行の拡張を追加。詳細は `.scratch/handoff/coded-assets.md` の neocity 節。
- 2026-12-14 近未来都市 `neocity` を素材 39 個 (+改良 3) だけで組んだ (tris 15.4 万、GLB 13 MB、GPU 2.7 ms)。人手の判断が残った箇所: 撮影帯・主題の高さ (picker の遮蔽に合わせた微調整)、街区の線 (上面図を見て数値調整)、素材の見た目判定。人の座標は規則化して手調整ゼロ。シートは `.scratch/cmp/lowpoly_sheet6_s.png`。
- 2026-12-14 neocity の見た目修正: 地面の明度を下げ模様を追加、店先/住居/駅/塔の地上面を分割、橙・黄の差し色、picker に thin_range/lift 規則 (撮影 overview/shopfront 追加)。素材 39/39、GLB 13.4 MB、GPU 2.7-3.1 ms。街灯 7 m 間隔のため rail_station の中景の柱は残る。
- 2026-12-14 coded の種類 (building/tower/…) の定義を `coded/style.py` の `STYLE` 表 1 か所に集約 (上限・側面検査・シート枚数・Kenney 参照・表示順)。種類追加の編集箇所 5 ファイル → 1 項目。wafuu 33 / neocity 39 の results.json は整理前後で一致。
- 2026-12-14 cove (海賊の入り江) の coded 素材 44 個 (building 6 / tower 3 / structure 7 / ship 5 / prop 13 / plant 5 / rock 5) を新しい種類 `ship` (2300 tris、根拠 Kenney ship-wreck 2282) と `rock` (560 tris、rocks-sand-a 552) を足して作成、初回 27/44 -> 最終 44/44 合格。街でない題材: 岩は円盤の積層で要手直し、ヤシ・帆船は少し手直し。世界は未作成、置き方は `.scratch/handoff/cove-assets.md`。
- 2026-12-14 coded cove の岩 5 個 (rock_small/medium/large, cliff_block, sea_arch) を多角形の積層から凸包 (`Kit.hull` + `coded/rock_points.py`) に作り直し、岩として読める水準に (三角形 18-168、3 色、5/5 合格、SPEC 寸法維持)。
- cove (海賊の入り江, 地形主役の 6 世界目): 手順・計測・残りは `.scratch/handoff/world-pipeline.md` の cove 節。
- 2026-12-14 cove の見た目修正: 霧を世界の広がりから決める規則 (`godot/fog_rule.gd`、既存 5 世界は 0.003 のまま、cove 0.00093)、海を深度ランプ+泡の 1 枚面に、崖の変種 3 種、砦の石積み/石畳/大砲 8、ヤシ 83。素材 46 合格、GLB 10.7 MB、GPU 約 2 ms。
- 2026-12-14 撮影画像の自動検査 `review-shots` (`shot_review/`、標準ライブラリのみ、1 枚約 2 秒) を実験: 霞 (spread/black、空を除く) は不良 6 枚中 3 枚を検出・良 19 枚で誤検出 0 (学習データ上)、無地の面 (最大同色領域) は主役の海と重なり分離できず判定に未使用。表は `.scratch/shot_review/calibration.md`。
- 2026-12-14 coded に `blank` 検査 (`check_blank.py`、建物・塔の目の高さの無地の面): 1 側面の最大無地長方形では不良 3 本 (neocity の地上階未分割の塔) と良 21 本が分離できず、「3 番目に大きい側面 >= 17.5 m2」で分離 (不良 20.3-50.0 / 良 最大 15.0、不良 3 件だけの校正で余裕は薄い)。校正表 `.scratch/coded/blank_check/calibration.md`。
- 2026-12-14 neocity の blank 不良 3 塔を検査出力だけで修正: tower_bridge (地上窓割り+右塔ガラスを上下 2 色、blank 23.0→3.6、984→1464 tris)、tower_podium (`base_bays` に doors 引数、70/50/50/21→3.4、752→1388)、tower_round (地上階に窓 15 枚、20.3→4.1、1192→1360)。neocity 39/39。
- 2026-12-14 snow (雪山の集落) 素材 46 個 (`bl/coded/snow/`、建物 7・塔 2・構造物 9・乗り物 3・小物 12・植物 5・岩 8): 初回合格 24/46 (落ち: size 19、colors 3、blank 0・sides 0)、最終 46/46、世界は未作成。`blank` が無くても見逃した素材は 0 (最大は station_valley 7.0 m2、閾値 17.5)。種類追加なし、色 4 追加 (snow snow_sh log pine、32/32 満杯)。引き継ぎ `.scratch/handoff/snow-assets.md`。
- 2026-12-14 snow_village (雪山の集落) を組み立て: 家 約 20・木 約 1000・崖 約 40・峰 34・ロープウェイ、三角形 552,818、overview GPU 2.55 ms。review-shots は 3 周目で 5/5 合格 (落ちたのは overview の haze のみ)。霧の規則に起伏項 (relief > 60 m で density *= 60/relief) を追加、既存 6 世界は不変。詳細は world-pipeline.md の snow_village 節
- 2026-12-14 snow_village の地面を細かいノイズから量子化した大きな面に変更 (斑が消え平らな塗りの他世界と揃う)、撮影位置の選択に `Shot.prop_range` (既定無効) を追加して bridge/chapel の前景の被りを回避。review-shots 5/5 ok、GLB 7.0 MB、overview GPU 2.54 ms。flat shading は不採用。詳細は world-pipeline.md
- 2026-12-14 jungle (密林の遺跡) 素材 53 個 (`bl/coded/jungle/`、建物 4・塔 1・構造物 15・小物 13・植物 11・木 3・岩 6): 初回合格 25/53 (落ち: size 25、colors 8、tris 1、segs 3、blank 0・sides 0)、最終 53/53、世界は未作成。種類 `tree` を追加 (900 tris)、色見本を 32 -> 64 セルに拡張 (既存 32 セルの位置は不変、新 8 色)。アーチは出来なかった。苔の塊と vine_hang は要手直し。引き継ぎ: `.scratch/handoff/jungle-assets.md`。
- 2026-12-14 jungle 見直し: 木 +3 (tree_emergent/leaning/spreading)、arch_corbel 新規、苔を厚み+垂れに、石をタイル化、岩の苔を天面だけに、vine_hang/wall を作り直し。57/57 合格、既存 4 題材も合格維持。ピラミッドの遠目の平板さは残る。詳細は `.scratch/handoff/jungle-assets.md`。
- 2026-12-14 jungle ピラミッドを 4 素材 (pyramid_base/terrace/mid/shrine、各 1400-1770 tris・8 色) に分割して作り直し (旧 temple_pyramid 削除): 目地付き石ブロック 3 段の明暗、隅石、笠石、文様帯、前の大階段 + 袖壁 + 仮面石柱、背面小階段、祠 (開口・まぐさ・櫛状屋根飾り)、厚い苔塊。色 ruin_lt を追加 (計 42/64)。jungle 全合格。積む高さは `.scratch/handoff/jungle-assets.md`。
- 2026-12-14 jungle_ruins (密林の遺跡) を組み立て: 素材 59 全て使用、木 1255・総三角形 約 69 万・GLB 4.9 MB、overview GPU 2.57 ms。review-shots は 3 周で全 ok。残り: 川の手前の無地な泥・水の色が淡い・全体の暗さ (`.scratch/handoff/world-pipeline.md` の jungle_ruins 節)
- 2026-12-14 霧を全世界共通の定数 0.001 に統一 (`godot/fog_rule.gd`、規則は廃止)、8 世界を撮り直して `.scratch/cmp/lowpoly_sheet9.png` を更新。jungle_ruins は川・滝・石畳・ピラミッド色・テントを直した。
- 2026-12-14 渋谷駅前の OpenStreetMap 実データ取得 `osm shibuya` (`osm/`、標準ライブラリのみ、Overpass、中心 35.6595/139.7005 の半辺 350 m): 建物 806 (高さあり 71%)・道路 939・鉄道 105・横断 306 をメートル座標に変換し `.scratch/osm/shibuya/map.png` に上面図。データは OpenStreetMap (ODbL、© OpenStreetMap contributors)、`.cache/osm/` は git に入れない。
- 2026-12-14 coded テーマ shibuya (渋谷駅前の目印と街の小物・乗り物、41 素材、`bl/coded/shibuya/`) を追加: 初回 33/41 合格 -> 最終 41/41 (検査は緩めず)、色 bronze/uguisu を追加 (計 47/64)、新しい kind なし。弱い物 (cylinder_tower はサイロ風、dog_statue は猫風、planter_ring) と向きの規則は `.scratch/handoff/shibuya-assets.md`。
- 2026-12-14 shibuya (渋谷駅前 700 m) の骨格世界: OSM の輪郭から建物 821 (様式 4 種: 雑居ビル・高層ガラス・大型商業・低い屋根)・道路 531・白線 677・横断歩道 143 (スクランブルは対角を補完) を `bl/osm_plan_*.py` (純 Python) と `osm_geo_*.py` で組み、1 つの色見本 UV で描画。三角形 17.1 万・GLB 11.9 MB・ビルド 8 秒・Godot 240 fps。review-shots は overview のみ haze (真俯瞰)。引き継ぎ: `.scratch/handoff/shibuya-world.md`
- 2026-12-14 shibuya 看板・目印工程: 横断歩道を歩く方向に直角な縞に (幅 9/5/3.5 m、補完の対角は削除)、footway 帯を廃止、縁石と停止線を追加、配色を暗い窓の白灰ベージュ茶へ (色 +6 = 53/64)、袖看板・屋上広告・壁の画面・設備と目印 14 棟の表 (`osm_plan_landmarks`) を計画層で配置 (付属物 337 個)。三角形 30.6 万・GLB 14.0 MB・240 fps。review-shots 全 8 枚 ok。引き継ぎ: `.scratch/handoff/shibuya-world.md`
- 2026-12-14 shibuya 第 3 工程: OSM の点(木・街灯・地下鉄入口・像など)取得、JR/銀座線/首都高の高架・電車・車 155・信号・街灯・柵・木・広場の小物・センター街の門を追加 (517k tris / GLB 15.5 MB / gpu 2.15 ms)。詳細 .scratch/handoff/shibuya-world.md
- 2026-12-14 shibuya 仕上げ: 超高層 (60 m 以上) を暗い濃色ガラス + 基壇 + 冠 + 3〜5 階ごとの帯 + 太い方立に (`osm_geo_tower`、party 面にも張る)、全景を南上空 140 m へ、街灯の柱を視線から外す姿勢補正、横断歩道の重なり除去 (`osm_geo_stripes`)、門はセンター街の壁際に収まる所が無く元位置のまま。520.8k tris / GLB 15.8 MB / 240 fps、review-shots 12 枚 ok。引き継ぎ: `.scratch/handoff/shibuya-world.md`
- 2026-12-14: コード製素材に上位等級 fine を追加(曲面基本形 loft/tube/lathe、豊かさの下限検査、試作 fine/sedan)。校正は .scratch/synty_cmp/calibration.md、数値の根拠は coded/CLAUDE.md。
- 2026-12-14: fine 等級の素材を sedan/bus/park_bench/lamp_post/street_tree/corner_shop の 6 種に拡充、Synty 比較は `.scratch/synty_cmp/tri_sheet_s.png`・`tri_metrics.md`。
- 2026-12-14: 色見本の容量を 64→217 セルに拡張(空き帯の 16px 格子、既存 UV 不変、neocity 確認画像・colormap は画素差 0)。fine の車を sedan 改良 + 色違い 5 + taxi/kei_car/van/truck_small に拡充(全 11 台合格)。詳細は `.scratch/handoff/coded-assets.md`。
- 2026-12-14 shibuya: 車・バス・木・街灯・ベンチを fine テーマの素材に入れ替え (対応表 `osm_plan_fine.SWAP`、世界は shibuya と fine の 2 テーマを読む、色見本は全テーマ同一)。車種構成を taxi 30 / 乗用車 6 色 30 / van 15 / kei 12 / truck 8 / bus 5 % に。167 万 tris / GLB 21.3 MB、gpu 最大 3.5 ms (目安内)。詳細 `.scratch/godot/shibuya_fine_perf.md`・`.scratch/handoff/shibuya-street.md`。
- 2026-12-14: fine 路上小物 9 種 (traffic_signal/ped_signal/guard_rail/bollard/vending_red/vending_white/utility_box/info_board/planter_ring) を追加、全て自動検査合格 (tris 436-700, 色 3-8)、世界への入れ替えは未実施。比較 `.scratch/synty_cmp/props_a1.png` `props_a2.png`。
- 2026-12-14: fine 電車 3 種 (train_green 5480 / train_green_cab 6134 / train_yellow 4616 tris、色 6-8、全て自動検査合格、色の追加なし)。loft 断面の車体 + 窓・両開き扉・屋根の冷房・パンタ・台車・幌。tiny 下限は正八面体のリベットで満たした。標準版との比較 `.scratch/train/cmp_side_s.png`、世界への入れ替えは未実施。
- 2026-12-14 shibuya: 信号・柵・自販機・電車など路上小物 12 種を fine 素材へ 2 回目の入れ替え (`osm_plan_fine.SWAP` に追加、世界内は `fine/<名>`): 三角形 1.68M -> 1.91M、GLB 21.3 -> 22.6 MB、gpu_ms 最大 3.9 ms (cars_near)・fps 240 で目安内、配置のずれなし (腕の長さは SPEC 幅から導出)、近景ポーズ props_near / train_near を追加、表は `.scratch/godot/shibuya_fine_perf.md`。
- 2026-12-14: 渋谷の雑居ビル上階と 1 階の店に、コード生成のトリムシート (1024px、壁 3・窓 2・店先 3 行) を貼って壁に模様を付けた。三角形 -1.4%、gpu_ms 最大 4.0 ms (cars_near)。仕組みは `.scratch/handoff/shibuya-world.md` の「トリムシート」節。
- 2026-12-15: 渋谷のトリムシートを commercial / panel / low_roof / tower と目印 14 棟へ拡張 (カーテンウォール 3 行・連窓・パネル窓・小窓を追加、窓ガラス色は建物ごとに 3 種、壁の目地を濃く、シート 2048x4096)。三角形 1,880,329 -> 1,872,675、gpu_ms 最大 3.99 ms (cars_near)、VRAM 290 -> 382 MB。仕組みは `.scratch/handoff/shibuya-world.md` の「トリムシート」節。
- 2026-12-15 渋谷の標高: 国土地理院の標高タイル DEM5A (テキスト、z15、4 枚、`.cache/gsi/shibuya/`) を `osm shibuya --elev` で取得し 5 m 格子の HeightField にした (領域 ±350 m は 11.9〜35.2 m、スクランブル交差点 15.2 m、道玄坂 +11.3 m / 3.1%、宮益坂 +8.8 m / 5.1%)。世界への反映は未実施。出典の書き方: 「出典: 国土地理院 標高タイル(基盤地図情報 数値標高モデル)を加工して作成」+ https://maps.gsi.go.jp/development/ichiran.html。詳細は `.scratch/handoff/shibuya-world.md` の「標高」節。
- 2026-12-15 shibuya: 標高 (DEM5A 5 m 格子) を世界に反映 (第 1 段): 地面・路面は辺 6 m 以下に分割して `ground(x, y)` を足し、建物は通り側の地面の中央値まで持ち上げて基礎のスカート、付属物は地面か建物の床に従う (高架・電車・架線柱・車の傾きは第 2 段)。三角形 1.87M -> 1.98M、GLB 21.9 -> 30.6 MB、gpu_ms 最大 4.01 ms (cars_near)。仕組みは `.scratch/handoff/shibuya-terrain.md`。
- 2026-12-15 渋谷 地形 第 2 段: 首都高は地面 + 13 m (勾配 4.5% 以内)、鉄道高架は水平のまま橋脚/擁壁/坑口に分割、歩道橋は両端の高い方 + 5.5 m、車とガードレールは前後の地面で縦傾き。詳細 .scratch/handoff/shibuya-terrain.md
- 2026-12-15 fine 街の構造物 14 種 (subway_entrance / police_box / street_arch / bike_rack / station_canopy / catenary_mast / billboard_frame_a-c / screen_giant|wide|tall / roof_tank / roof_unit) を `coded/fine/` に追加。structure の fine 基準を市販パックの屋外構造物 28 件から測定 (tris 1100 / 色 8 / feat_edge 2.1、根拠は `.scratch/synty_cmp/calibration.md`)。全件が検査を通過、世界への差し替えは未実施。
- 2026-12-15 渋谷の看板に図柄: 店の上の帯 16 種 / 壁の大看板 8 種 + 内側 12 種 / 縦長 16 種をコードで描きトリムシートへ追加 (SHEET_H 2048→2816、`trim_sign_*.py` / `osm_geo_trim_sign.py`)。地色は頂点カラー乗算、図柄は暗色と中間色のみ、文字は横棒の並びで代替。三角形 1,972,933→1,972,389、GLB 30.54→30.77 MB、gpu_ms 最大 4.09 (cars_near 再測定)、VRAM 408 MB。
- 2026-12-15 fine 画面 3 種 (screen_giant|wide|tall) を廃止 (大きな平らな板が主役の物は feat_edge の下限に合わず、格子が窓に見える。大型画面は標準版のまま)。渋谷の地下鉄入口・交番・商店街の門・自転車ラック・駅の庇・架線柱・屋上広告 3 種・屋上の物 2 種 (計 11 種) を fine に入れ替え: 三角形 1,972,389 -> 2,001,257、GLB 30.77 -> 31.10 MB、gpu_ms 最大 3.78 (signs_near、基準 5 ms 以下)。地下鉄入口の開口は壁・車線を避けて向きを決める。詳細 .scratch/handoff/shibuya-street.md
