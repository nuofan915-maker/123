# 单位换算

Windows 10、Android Termux 和 Android APK 共用换算核心的离线单位换算器。Python 3.9+；CLI/Termux 换算只用标准库，APK 界面使用 Kivy。

## Android APK（优先交付方向）

项目根目录的 `main.py` 是独立的触屏界面，仍调用 `unit_convert/` 中的同一份换算核心。界面依赖 Kivy；APK 使用 Buildozer 和 python-for-android 打包，因此“零第三方依赖”只适用于原 CLI/Termux 运行方式。APK 安装后无需 Termux 或 Termux:Widget。

在 Linux 或 WSL Ubuntu 中安装 [Buildozer 构建环境](https://buildozer.readthedocs.io/en/latest/installation/)，进入本项目目录后执行：

```bash
buildozer -v android debug
```

生成的调试 APK 位于 `bin/`。首次构建会下载 Android SDK、NDK 和 Python/Android 组件，必须能访问网络。当前项目附带 `buildozer.spec`，默认只生成适合 ARM64 手机的 APK。

GitHub Actions [第 8 次构建](https://github.com/nuofan915-maker/123/actions/runs/49122949267) 已成功生成 `unitconvert-1.0.0-arm64-v8a-debug.apk`。在该页面下载 `unit-convert-apk` 构建产物 ZIP，解压后把 APK 传到手机并安装。它是调试签名的安装包，尚未在 Realme GT5 上启动验收。

图标文件是项目根目录的 `android_icon.png`。可直接换成自己的方形 PNG，再重新构建 APK；也可运行 `python make_android_icon.py` 恢复示例图标。安装后的应用图标不能在应用内部随意更换，需重新构建安装包。该触屏界面有左侧类别列表、单位模糊搜索、原单位和目标单位选择框及交换按钮。搜索完整类别名（例如“长度”或“length”）会立即切换类别，无需再点搜索结果；输入单位名则实时显示候选。点击按钮或单位选择框会播放短提示音。

界面所有文字均已更换字体：标题与左侧类别使用 Ma Shan Zheng，搜索、输入、单位、按钮、提示和结果使用更易辨认的霞鹜文楷。两款字体随包附带，许可证分别见 `assets/fonts/OFL-MaShanZheng.txt` 和 `assets/fonts/OFL-LXGWWenKai.txt`。提示音在 `assets/tap.wav`，可用 `python make_tap_sound.py` 重新生成。

## 快速使用

- 双击 `convert.pyw` 打开 GUI。此文件默认指向 `D:\codexwork`，因此项目不要随意移动。
- 在项目目录运行 `python -m unit_convert` 也会打开 GUI。
- 运行 `python -m unit_convert 5 km mi` 使用 CLI。有参数会进入 CLI。
- 运行 `python -m unit_convert --dialog` 进入适合 Termux:Widget 的逐行输入模式。输入 `100 C`、`F` 即得到结果；第一行直接回车会复用上次的数值和源单位；输入 `q` 退出。

更多命令：`--categories`、`--list length`、`--search 公里`、`--interactive`、`--paste`（从标准输入读取一行 `value from to`）、`--version`。进制示例：`python -m unit_convert 0xff --to-base 2`；无前缀数字默认十进制，亦可指定 `--from-base 10 --to-base 16`。普通换算支持 `5km mi`、`1,000 m km`、`5k m km`。

`--list` 只显示符号与 factor，适合手机窄屏；用 `--search` 查询单位全称。

## Realme GT5 / Termux 桌面图标

1. 安装同一来源、签名匹配的 Termux 和 Termux:Widget（例如均从 F-Droid 安装）。
2. 在 Termux 中打开项目目录并安装：

   ```bash
   pkg update && pkg install python git
   pip install .
   alias uc="python -m unit_convert"
   ```

3. 安装桌面脚本并赋予执行权限：

   ```bash
   mkdir -p ~/.shortcuts
   cp termux/unit-convert.sh ~/.shortcuts/unit-convert.sh
   chmod +x ~/.shortcuts/unit-convert.sh
   ```

4. 在手机桌面长按 → 添加小部件 → Termux:Widget → 选择 `unit-convert.sh`。点击后脚本在 Termux 前台终端运行，按提示逐行输入。若小部件未显示新脚本，按其刷新按钮。

要给桌面快捷方式设置自定义图标，可把 PNG 图片放在 `~/.shortcuts/icons/unit-convert.sh.png`，再从 Termux:Widget 创建快捷方式。此功能及具体显示效果需在手机启动器上验证。

脚本使用 Termux bash 的绝对路径，并显式设置 `PATH`。首次点击时若 Termux 尚未在后台运行，启动延迟几秒属正常现象。可用 `printf '100 C\nF\nq\n' | python -m unit_convert --dialog` 检查输入流程。

手机验收：在 Termux 中执行 `python --version`、`python -m unittest discover tests` 和上述 `printf` 命令；执行 `test -x ~/.shortcuts/unit-convert.sh && echo executable` 检查权限。然后点击桌面入口，实测输入 `100 C`、`F`、`q` 是否能逐行交互。若小部件无法自动打开前台终端，检查 Termux 的“显示在其他应用上层”权限。

## 桌面入口

**方式 A（推荐）**：先确认 `dist\单位换算.exe` 已生成，再双击 `install.bat`。它会在桌面创建带换算图标的 **单位换算** 快捷方式，指向项目中的 exe；双击快捷方式即可打开 GUI，目标电脑不需要安装 Python。项目移动后请重新运行安装脚本。项目根目录的 `convert.pyw` 仍可作为源码运行入口。

**方式 B**：运行 `python -m pip install .`，然后创建指向 `python -m unit_convert` 的桌面快捷方式。`pip install .` 需要构建工具 setuptools；普通源码运行不需要安装依赖。

也可以选用打包版 `dist\单位换算.exe`，双击即可打开 GUI，无需在目标电脑安装 Python。要自行打包，先安装 PyInstaller，再在项目根目录运行：

```powershell
python -m pip install pyinstaller
python make_desktop_icon.py
python make_ui_sounds.py
python -m PyInstaller --noconsole --onefile --name 单位换算 --icon assets/unit-convert.ico --add-data "assets;assets" unit_convert/__main__.py
```

## 验证

```powershell
python -m unittest discover tests
```

GUI 手动验收：双击打开 → 在左侧选择温度 → 输入 `100`，原单位选 `C`，目标单位选 `F` → 点击换算看到 `212 F` → 切换类别并确认两个单位下拉框随之刷新。搜索 `长度`、`cha`、`chan`、`changdu` 或 `changdi` 应显示“长度”类别并实时切换，不用再点搜索结果；搜索 `公里` 或近似拼写 `kilomter` 可双击结果定位到对应原单位。输入 `5cm` 时只取数值 `5`，按下拉框中选定的原单位换算；输入 `5乱码` 应显示错误。悬停或点击控件应有轻柔音效，可用右下角“音效”开关关闭，也可选“柔铃”“水滴”“木音”。再检查【单位表】、【关于】、回车换算、进制前缀和任意进制输入。

## 说明

数据单位中 KB/MB/GB 使用 1000 倍，KiB/MiB/GiB 使用 1024 倍。温度经摄氏度中转。结果使用 6 位有效数字，极大或极小值用科学计数法。进制换算仅支持非负整数。

本项目采用 MIT 许可证，见 `LICENSE`。
