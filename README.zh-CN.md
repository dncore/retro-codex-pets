[English](README.md) | 简体中文

# Retro Codex Pets

五个像素风的 Codex / ChatGPT 桌面宠物，图案取自游戏原版 sprite：两位来自《The Ninja Warriors》的忍者机器人、《Mega Man X》中的 X 本人，以及《Mega Man X4》中 X 的两套装甲。每个都是完整的 V2 宠物包——待机、左右奔跑、挥手、跳跃、失败、等待、工作、检视，外加全部十六个注视方向——它会跟着 agent 的进度做反应，而不只是傻站着。每个宠物包还附带一张 **V1 兼容精灵图**（`spritesheet-v1.webp`），用于 ChatGPT 网页版（以及桌面端内的网页式 **上传宠物** 入口）：该入口目前仍然只接受 9 行、`1536x1872` 的格式。

下面的预览就是宠物本身，逐帧时长与下方的表格一致。

## Kunoichi

![Kunoichi：待机、向右奔跑、向左奔跑、挥手、跳跃、等待、失败、工作、检视、注视扫描](previews/nw-kunoichi.gif)

绯红装甲的女忍者机器人，双持苦无。`nw-kunoichi` —— 《The Ninja Warriors》

## Ninja

![Ninja：待机、向右奔跑、向左奔跑、挥手、跳跃、等待、失败、工作、检视、注视扫描](previews/nw-ninja.gif)

重型钢铁机器人，前臂伸缩刀刃。`nw-ninja` —— 《The Ninja Warriors》

## X (Fourth Armor)

![X 第四装甲：待机、向右奔跑、向左奔跑、挥手、跳跃、等待、失败、工作、检视、注视扫描](previews/x4-fourth-armor.gif)

白金配色的空气动力装甲，等离子炮与悬浮靴。`x4-fourth-armor` —— 《Mega Man X4》

## X (Ultimate Armor)

![X 究极装甲：待机、向右奔跑、向左奔跑、挥手、跳跃、等待、失败、工作、检视、注视扫描](previews/x4-ultimate-armor.gif)

紫罗兰装甲，金色羽翼头冠，究极冲击。`x4-ultimate-armor` —— 《Mega Man X4》

## Mega Man X

![Mega Man X：待机、向右奔跑、向左奔跑、挥手、跳跃、等待、失败、工作、检视、注视扫描](previews/mega-man-x.gif)

经典蓝色装甲与手炮 X-Buster。`mega-man-x` —— 《Mega Man X》

## 安装

### macOS、Linux 或 Git Bash

```sh
curl -fsSL https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.sh | bash
```

这条命令会把五个宠物全部装进 `$CODEX_HOME/pets`（默认为 `~/.codex/pets`）。然后在 ChatGPT/Codex 桌面端里打开 **Settings -> Pets**（或 **Settings -> Appearance -> Pets**）选中你的宠物，输入 `/pet` 让它出场。

只装其中几个，或从本地仓库安装：

```sh
# 只装指定宠物
curl -fsSL https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.sh | bash -s nw-kunoichi x4-ultimate-armor

# 列出可用 id，或查看全部选项
curl -fsSL https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.sh | bash -s -- --list

# 从 clone 出来的仓库安装：直接复制本地文件，不下载
git clone https://github.com/dncore/retro-codex-pets && cd retro-codex-pets && ./install.sh
```

### Windows（PowerShell）

```powershell
irm https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.ps1 | iex
```

这条命令会把宠物装进 `$env:CODEX_HOME\pets`（未设置 `CODEX_HOME` 时为 `%USERPROFILE%\.codex\pets`）。在本地 checkout 里也可以直接运行 `.\install.ps1`，或 `.\install.ps1 nw-ninja x4-fourth-armor` 只装指定宠物。然后在 ChatGPT/Codex 桌面端打开 **Settings -> Pets**，必要时点刷新，再选择宠物；输入 `/pet` 显示。

`CODEX_HOME` 指定 Codex 数据目录，`PET_REF` 指定从哪个分支或 tag 下载：

```sh
CODEX_HOME=/tmp/codex-test ./install.sh      # 装到别处
PET_REF=some-branch ./install.sh             # 指定分支，或 tag
```

```powershell
$env:CODEX_HOME = 'D:\codex-test'; .\install.ps1
$env:PET_REF = 'some-branch'; .\install.ps1
```

安装脚本先把整个包装进暂存目录，文件都到齐后才替换，所以网络中断不会给你留下半个宠物。卸载：

```sh
rm -rf "${CODEX_HOME:-$HOME/.codex}/pets/nw-ninja"
```

```powershell
Remove-Item -Recurse -Force "$HOME\.codex\pets\nw-ninja"
```

手动安装：macOS/Linux 把 `pets/<id>/pet.json` 和 `pets/<id>/spritesheet.webp` 复制到 `~/.codex/pets/<id>/`；Windows 复制到 `%USERPROFILE%\.codex\pets\<id>\`。`spritesheet-v1.webp` 对桌面端是可选的，它是传给 ChatGPT 网页版“上传宠物”的文件（见下）。官方文档：[ChatGPT / Codex 宠物](https://learn.chatgpt.com/docs/pets)。

## 在 ChatGPT 网页版使用（上传宠物）

桌面端的本地自定义宠物和网页版 **上传宠物** 是两条不同的路径：

- **桌面端（macOS / Windows）** 读取本地目录：`pet.json` + V2 `spritesheet.webp`（`1536x2288`，11 行，73 个必需动画帧加第 0 行第 6 列的中立帧，含全部 16 个注视方向）。
- **ChatGPT 网页版**（以及从 ChatGPT 客户端进入的网页式 **Settings -> Personalization -> Pet -> Select pet -> Upload pet** 入口）要求透明 PNG 或 WebP **恰好 `1536x1872`**，即 V1 的 8×9 布局：57 帧，没有注视行。把 `1536x2288` 的 V2 精灵图直接传上去会被拒绝。

在这个入口请上传本仓库的 **`pets/<id>/spritesheet-v1.webp`**（安装脚本也会把它复制到已安装的宠物目录里）。它由 V2 图集确定性导出：保留第 0~8 行，去掉第 9~10 行，并且**把第 0 行第 6 列清成完全透明**——因为这一格在 V1 里属于未使用单元格，不能有图像。直接把 V2 顶部九行裁下来并不是合法的 V1 图集：V1 校验会报 `idle row 0 unused column 6 is not transparent`。

V1 兼容图只包含九个标准动画；十六个注视姿态只存在于桌面端使用的 V2 图集里。

## Windows 桌面端回退（V1 包）

有些 Windows 桌面端版本会在 **Settings -> Pets** 里静默忽略合法的 V2 自定义宠物，而同一个文件夹在 macOS 上却能正常显示（openai/codex#33220）。如果遇到这种情况，可以安装 `pets-v1/` 里的独立 **V1 回退包**：

```powershell
# 从本地 checkout 安装
.\install.ps1 -V1

# 或直接在线运行
iex "& { $(irm https://raw.githubusercontent.com/dncore/retro-codex-pets/main/install.ps1) } -V1"
```

在 macOS/Linux 的本地 checkout 里对应的命令是 `./install.sh --v1`。

每个 V1 回退包都是一个完整独立的宠物包（`pet.json` 里 `"spriteVersionNumber": 1`，配一张 `1536x1872` 的 `spritesheet.webp`）。它以 `<id>-v1` 的目录名安装——例如 `mega-man-x-v1`，显示名为 **Mega Man X (V1)**——与 V2 包并存，不会覆盖 V2 包。在 **Settings -> Pets** 里选择名字以 **(V1)** 结尾的那一项即可。V1 回退包以 8×9 网格、`192x208` 单元格播放九个标准动画，没有十六个注视姿态。如果你的 Windows 版本已经能显示 V2 宠物，就继续用 V2；回退包只是兼容路径。不要把 V2 包里的 `spriteVersionNumber` 直接改成 `1`——11 行的图集会被按错误的布局读取。

手动安装时，把 `pets-v1/<id>/` 整个目录复制到 `%USERPROFILE%\.codex\pets\<id>-v1\`。

## 宠物包里有什么

宠物包是以 id 命名的目录，里面有一个 `pet.json` 清单和 V2 精灵图。这里五个宠物都是 **精灵版本 2**（V2），也就是引入了注视姿态的那版图集格式；每个目录还带一张 `spritesheet-v1.webp`（9 行网页兼容导出），桌面端不会读它，因为清单指向的是 `spritesheet.webp`。另有 `pets-v1/<id>/` 存放一套完整的 V1 回退包，供 Windows 回退以及需要清单驱动的 9 行图集的场景使用。

```json
{
  "id": "nw-kunoichi",
  "displayName": "Kunoichi",
  "description": "Kunoichi (クノイチ) - agile female ninja android from The Ninja Warriors, sleek crimson armor with dual kunai blades and deadly acrobatic combat.",
  "spriteVersionNumber": 2,
  "spritesheetPath": "spritesheet.webp"
}
```

V2 精灵图为 `1536x2288` 的无损 WebP，每个 15-40 KB——比一张截图还小。每张是 8 列 11 行的网格，单元格 `192x208`：共 73 个必需动画帧，加上第 0 行第 6 列的中立帧，其余 14 格完全透明。V1 导出为 `1536x1872`（8×9，57 个必需帧，15 个透明格）。

| 行 | 轨道 | 帧数 | 逐帧时长 | 含义 |
|----:|-------|-------:|--------------------|---------------|
| 0 | idle | 6 (+1 中立) | 280, 110, 110, 140, 140, 320 ms | 待机呼吸；第 6 列是中立槽 |
| 1 | running-right | 8 | 120 ms，末帧 220 ms | 向右移动 |
| 2 | running-left | 8 | 120 ms，末帧 220 ms | 向左移动 |
| 3 | waving | 4 | 140 ms，末帧 280 ms | 打招呼 |
| 4 | jumping | 5 | 140 ms，末帧 280 ms | 起跳落地 |
| 5 | failed | 8 | 140 ms，末帧 240 ms | 出错了 |
| 6 | waiting | 6 | 150 ms，末帧 260 ms | 卡在等你 |
| 7 | running | 6 | 120 ms，末帧 220 ms | 任务进行中 |
| 8 | review | 6 | 150 ms，末帧 280 ms | 检视已完成的工作 |
| 9-10 | look | 8 + 8 | 不计时 | 十六个注视姿态，从正上方起顺时针每 22.5° 一个 |

自己画宠物时需要注意的几点：

- **第 0 行第 6 列是中立槽，第 7 列必须为空。** V2 的待机行播放第 0~5 列。这五个宠物都在第 6 列放了待机/中立姿态，第 7 列保持完全透明：新的 V2 规范要求新制作的图集复制一张中立帧，以兼容桌面端生成的宠物；桌面端自带的 `validate_atlas.py --require-v2` 会对空白第 6 列报 `idle row 0 column 6 is empty or too sparse`（较新的 `work-pets` 0.1.10 校验器对已有图集允许该格留空，但仍建议新图集填入）。指针没有方向时回落到 idle，而不是这一格。到了 **V1** 导出里，这一格变成未使用槽，所以 `spritesheet-v1.webp` 会把它清空。
- **注视行是姿态，不是动画。** Codex 根据指针角度挑一格，所以预览里替你把十六格扫了一遍。
- **待机用的是原始时长。** Codex 自己的表把这六个时长整体乘以六，把一次呼吸拉得极慢；预览 GIF 用的是原始时长。
- **挥手、跳跃、失败、检视是一次性的“瞬间”。** 它们把整行播几遍，然后回到待机。等待和两个奔跑行是“状态”，只要状态还在就一直循环。

## 重新生成预览

```sh
python3 -m pip install pillow numpy
python3 tools/make_v1_sheets.py                      # 重新生成 pets/<id>/spritesheet-v1.webp 和 pets-v1/<id>/
python3 tools/make_v1_sheets.py --check              # 核对 V1 图与 V1 回退包都与 V2 源图一致
python3 tools/check_packages.py                      # 校验 V2 + V1 宠物包
python3 tools/make_previews.py                       # 生成 previews/<id>.gif
python3 tools/make_previews.py --scale 3 --background paper
```

生成脚本读取每个宠物包自己的清单和精灵图，按上表时长播放，并在棋盘格上以 2 倍最近邻放大合成卡片，方便看清透明区域。可用参数：`--pets-dir`、`--out-dir`、`--pets`、`--scale`、`--background {checker,paper,ink}`。

每个预览都会在 GIF 注释里记录它依据的图集 SHA-256，CI 会拿它和实际随包发布的图集比对。预览落后于精灵图时会直接检查失败，而不会被发布出去。

## 用别的 sprite 做自己的宠物

[`skills/sprite-to-codex-pet/`](skills/sprite-to-codex-pet/) 就是制作这些宠物所用的 agent skill，与宠物一起开源在这里。把游戏机原版 sprite、MUGEN 图包或你自己的像素画交给它，它会带 agent 走完整个流程：抠背景时不误伤角色自身的配色、从原图切出帧、整数倍最近邻缩放、逐帧解剖学锚定（消除抖动）、判断原图里哪几帧是招手哪几帧是失败、合成原图没有的姿态、最后装配图集。

随附 v2 图集规范（含 V1 网页导出规则）、24 条踩坑经验与解决方案，以及四个脚本——图集体检、去底清洗、快速校验、循环预览生成：

```sh
git clone https://github.com/dncore/retro-codex-pets /tmp/rp
cp -R /tmp/rp/skills/sprite-to-codex-pet ~/.claude/skills/     # 或 ~/.gemini/config/skills/
python3 -m pip install pillow numpy
python3 ~/.claude/skills/sprite-to-codex-pet/scripts/pet_doctor.py path/to/spritesheet.webp
```

各脚本的用途、以及它的抖动指标唯一会误导你的地方，见 [skill 的 README](skills/sprite-to-codex-pet/README.md)。

## 版权与致谢

本项目的精灵图取自其描绘的游戏原版 sprite：《The Ninja Warriors》（Taito）、《Mega Man X》与《Mega Man X4》（Capcom）。角色、设定、原始 sprite 与名称均归各自所有者所有。本项目不主张任何原创美术，也不主张对上述内容的任何所有权。

这是一个个人、非商业的同人项目：

- **完全没有盈利行为。** 这里的一切都不出售、不授权、不接受赞助、不进行任何变现——没有广告、没有付费内容、没有捐赠、没有推广链接、没有任何收入。
- **与官方无关。** 本项目未获得 Taito、Capcom 或 OpenAI 的授权、认可，与它们没有任何关联。
- **仅限非商业使用。** 发布这些宠物包，是为了让其他人能在自己的 Codex 里使用同一套宠物；不授权用于商业用途，也不授权将其纳入任何出售品中。
- **可应要求删除。** 如果您是相关权利的所有者并希望下架，请开 issue，我们会删除。

游戏本体由其权利方发行与再版，这些角色唯一官方来源是游戏本身。

## 许可

脚本与清单文件采用 MIT 许可——见 [LICENSE](LICENSE)。该许可覆盖本仓库的代码，不覆盖美术素材；角色及其原始 sprite 的权利归其所有者，如上所述。
