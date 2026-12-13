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
