# MPC-Video-Renderer-zh-CN — MPC Video Renderer 简体中文汉化包

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

基于 Python 标准库与 Win32 原生资源 API 的 [MPC Video Renderer](https://github.com/Aleksoid1978/VideoRenderer)（`MpcVideoRenderer64.ax` / `MpcVideoRenderer.ax`）简体中文汉化补丁，不修改代码段，仅替换：

- PE 资源：`RT_DIALOG #102`（33 项界面标签/按钮）与 `RT_STRING #7`（`设置` / `信息`）
- `.text` 常量区：唯一匹配的下拉框 UI 文本（原地等长/更短 UTF-16LE 替换，空余补 `\0`）

已测试版本：`MPC Video Renderer 0.11.1.2636`（64 位 `33/33` 对话框 + `30/30` 下拉框；32 位 `33/33` 对话框 + `29/30` 下拉框）。

## 环境要求

- Windows（简体中文区域 / 代码页 936，供 `.cmd` 中文提示显示）
- Python 3（已加入系统 `PATH`，无需安装第三方依赖）

## 使用方法

1. 将本文件夹放到 `MPC Video Renderer` 安装目录下（例如 `D:\PotPlayer\MpcVideoRenderer\MPCVR_CHS\`）。
2. **彻底关闭** PotPlayer / MPC-BE / MPC-HC。
3. 双击运行 `应用汉化_MPCVR.cmd`：
   - 会自动备份原版到 `backup\*.orig`
   - 调用 `patch_mpcvr_chs.py` 执行汉化并自动校验
   - 若失败会自动从 `backup\` 回滚
4. 重新打开播放器查看 MPC Video Renderer 属性页。

> 也可直接用命令行：
> ```bat
> python patch_mpcvr_chs.py path\to\MpcVideoRenderer64.ax
> python patch_mpcvr_chs.py --verify path\to\MpcVideoRenderer64.ax
> ```

## 还原英文原版

关闭播放器后，双击运行 `还原原版_MPCVR.cmd`。

## 说明

- `NV12`、`P010/P016`、`YUY2`、`HDR`、`Nits`、`RTX Video HDR`、`Bilinear`、`Bicubic`、`Lanczos`、`Jinc2m`、`Catmull-Rom`、`Mitchell-Netravali`、`ACES`、`Reinhard`、`Hable`、`Mobius`、`BT2390`、`Spline`、`ST 2094-10` 等专有名词保留英文。
- 本仓库**不包含**任何编译后的 `.ax` 二进制文件。
- 升级新版 MPC Video Renderer 后，请先清空 `backup\` 再重新运行 `应用汉化_MPCVR.cmd`。
