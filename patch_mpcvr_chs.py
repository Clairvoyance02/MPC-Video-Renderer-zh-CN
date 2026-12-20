"""MPC Video Renderer (MpcVideoRenderer64.ax / MpcVideoRenderer.ax) 简体中文资源汉化脚本.

仅使用 Python 标准库 + Win32 Resource API (RT_DIALOG / RT_STRING)，不修改代码段。
用法:
  python patch_mpcvr_chs.py <目标.ax路径> [--out <输出.ax路径>]
  python patch_mpcvr_chs.py --verify <已汉化.ax路径>
"""
import argparse
import ctypes
from ctypes import wintypes
import shutil
import struct
import sys

# 对话框 (RT_DIALOG #102) 精确文本映射；未列出的技术名词 (NV12/HDR/RTX Video HDR 等) 保持原样
DIALOG_TRANSLATIONS = {
    "Use Direct3D 11": "使用 Direct3D 11",
    "Texture format:": "纹理格式：",
    "Show statistics": "显示统计信息",
    "DXVA2 and D3D11 video processor": "DXVA2 / D3D11 视频处理器",
    "Use for:": "用于：",
    "Other supported formats": "其他支持格式",
    "Deinterlacing:": "去隔行：",
    "Double the frame rate when deinterlacing": "去隔行时帧率倍增",
    "Use for resizing": "用于画面缩放",
    "Request Super Resolution:": "请求超分辨率：",
    "Shader video processor": "着色器视频处理器",
    "Chroma upsampling:": "色度上采样：",
    "Upscaling:": "放大：",
    "Downscaling:": "缩小：",
    'Use the "Upscaling" method to reducing the frame to 50%': "缩放至 50% 时使用“放大”算法",
    "Use dithering": "使用抖动",
    "Use Blend deinterlacing for YUV 4:2:0": "YUV 4:2:0 使用混合去隔行",
    "Prefer Dolby Vision over PQ and HLG": "优先杜比视界 (高于 PQ/HLG)",
    "HDR:": "HDR：",
    "Dolby Vision:": "杜比视界：",
    "Measured peak": "实测峰值",
    "Windows HDR:": "Win HDR：",
    "Subtitle and OSD brightness:": "字幕/OSD 亮度：",
    "If passthrough is impossible or disabled, then:": "若无法直通或已禁用直通：",
    "Convert to SDR": "转换为 SDR",
    "Method:": "方式：",
    "SDR display nits:": "SDR 亮度：",
    "Swap effect:": "交换效果：",
    "Use exclusive fullscreen": "使用全屏独占模式",
    "Wait for VBlank before Present": "呈现前等待垂直消隐",
    "Adjust the frame presentation time": "调整帧呈现时间",
    "Reinitialize device when changing display": "切换显示器时重建设备",
    "Default": "默认",
}

# 字符串表 (RT_STRING #7) 映射
STRING_TRANSLATIONS = {
    "Settings": "设置",
    "Information": "信息",
}

# 硬编码在 .text/.rdata 中的下拉框 UI 文本（原地 UTF-16LE 等长或更短替换，空余补 \x00）
# 专有算法/标准名 (Bilinear/Bicubic/Lanczos/Jinc2m/ACES/BT2390/NV12 等) 保留英文
INPLACE_TRANSLATIONS = {
    # 统计信息字号
    "Fixed font size": "固定字号",
    "Increase font by window": "随窗口增大字号",
    # 纹理格式
    "Auto 8/10-bit Integer": "自动 8/10 位整数",
    "8-bit Integer": "8 位整数",
    "10-bit Integer": "10 位整数",
    "16-bit Floating Point": "16 位浮点",
    # 去隔行
    "Disable": "禁用",
    "Enable": "启用",
    "HACK future frames": "HACK 未来帧",
    # 请求超分辨率 (VSR)
    "for SD": "标清 SD",
    "for ≤ 720p": "≤ 720p",
    "for ≤ 1080p": "≤ 1080p",
    "for ≤ 1440p": "≤ 1440p",
    # Windows HDR
    "Do not change": "不改变",
    "Allow turn on (fullscreen)": "允许开启 (全屏)",
    "Allow turn on": "允许开启",
    "Allow turn on/off (fullscreen)": "允许开启/关闭 (全屏)",
    "Allow turn on/off": "允许开启/关闭",
    # HDR / 杜比视界
    "Ignore": "忽略",
    "Passthrough": "直通",
    "Same as HDR": "同 HDR",
    "Fixed": "固定值",
    "Metadata": "元数据",
    "Measured": "实测值",
    # 交换效果
    "Discard": "丢弃",
    "Sequential": "顺序",
    "Flip sequential": "翻转顺序",
    "Flip discard": "翻转丢弃",
    # 缩放算法（仅替换英文描述词）
    "Nearest-neighbor": "最近邻",
    "Bicubic sharp": "Bicubic 锐利",
}

LANG_EN_US = 0x0409
RT_DIALOG = 5
RT_STRING = 6
LOAD_LIBRARY_AS_DATAFILE_EX = 0x22  # LOAD_LIBRARY_AS_DATAFILE | LOAD_LIBRARY_AS_IMAGE_RESOURCE

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.LoadLibraryExW.restype = wintypes.HMODULE
k32.LoadLibraryExW.argtypes = [wintypes.LPCWSTR, wintypes.HANDLE, wintypes.DWORD]
k32.FindResourceExW.restype = wintypes.HRSRC
k32.FindResourceExW.argtypes = [wintypes.HMODULE, wintypes.LPCWSTR, wintypes.LPCWSTR, wintypes.WORD]
k32.LoadResource.restype = wintypes.HGLOBAL
k32.LoadResource.argtypes = [wintypes.HMODULE, wintypes.HRSRC]
k32.LockResource.restype = ctypes.c_void_p
k32.LockResource.argtypes = [wintypes.HGLOBAL]
k32.SizeofResource.restype = wintypes.DWORD
k32.SizeofResource.argtypes = [wintypes.HMODULE, wintypes.HRSRC]
k32.FreeLibrary.argtypes = [wintypes.HMODULE]
k32.BeginUpdateResourceW.restype = wintypes.HANDLE
k32.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
k32.UpdateResourceW.restype = wintypes.BOOL
k32.UpdateResourceW.argtypes = [
    wintypes.HANDLE,
    wintypes.LPCWSTR,
    wintypes.LPCWSTR,
    wintypes.WORD,
    ctypes.c_void_p,
    wintypes.DWORD,
]
k32.EndUpdateResourceW.restype = wintypes.BOOL
k32.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]


def make_int_resource(n: int):
    return ctypes.cast(n, wintypes.LPCWSTR)


def get_res(hmod, rtype: int, rname: int, lang: int = LANG_EN_US):
    hr = k32.FindResourceExW(hmod, make_int_resource(rtype), make_int_resource(rname), lang)
    if not hr:
        return None
    hg = k32.LoadResource(hmod, hr)
    sz = k32.SizeofResource(hmod, hr)
    ptr = k32.LockResource(hg)
    return ctypes.string_at(ptr, sz)


def read_sz_or_ord(data: bytes, pos: int):
    val, = struct.unpack_from("<H", data, pos)
    if val == 0:
        return ("", b"\x00\x00", pos + 2)
    if val == 0xFFFF:
        return (None, data[pos : pos + 4], pos + 4)
    end = pos
    while end + 1 < len(data):
        ch, = struct.unpack_from("<H", data, end)
        end += 2
        if ch == 0:
            break
    return (data[pos : end - 2].decode("utf-16le"), data[pos:end], end)


def encode_sz(s: str) -> bytes:
    return s.encode("utf-16le") + b"\x00\x00"


def pad4(buf: bytearray):
    while len(buf) % 4 != 0:
        buf.append(0)


def translate_dialog_ex(data: bytes):
    """重写 DLGTEMPLATEEX，保留样式/坐标/ID/字体/extraData，仅替换命中字典的文本。"""
    dlg_ver, sig = struct.unpack_from("<HH", data, 0)
    if not (dlg_ver == 1 and sig == 0xFFFF):
        raise ValueError(f"仅支持 DLGTEMPLATEEX，实际 ver={dlg_ver}, sig=0x{sig:X}")

    help_id, ex_style, style, count, x, y, cx, cy = struct.unpack_from("<IIIHhhhh", data, 4)
    pos = 26
    out = bytearray(data[:26])

    menu_txt, menu_raw, pos = read_sz_or_ord(data, pos)
    cls_txt, cls_raw, pos = read_sz_or_ord(data, pos)
    title_txt, title_raw, pos = read_sz_or_ord(data, pos)
    out += menu_raw + cls_raw
    replaced = 0
    if title_txt in DIALOG_TRANSLATIONS:
        out += encode_sz(DIALOG_TRANSLATIONS[title_txt])
        replaced += 1
    else:
        out += title_raw

    if style & 0x40:  # DS_SETFONT
        out += data[pos : pos + 6]
        pos += 6
        _, font_raw, pos = read_sz_or_ord(data, pos)
        out += font_raw

    for _ in range(count):
        pos = (pos + 3) & ~3
        pad4(out)
        out += data[pos : pos + 24]
        pos += 24
        _, wcls_raw, pos = read_sz_or_ord(data, pos)
        wtitle_txt, wtitle_raw, pos = read_sz_or_ord(data, pos)
        out += wcls_raw
        if wtitle_txt in DIALOG_TRANSLATIONS:
            out += encode_sz(DIALOG_TRANSLATIONS[wtitle_txt])
            replaced += 1
        else:
            out += wtitle_raw
        extra_len, = struct.unpack_from("<H", data, pos)
        out += data[pos : pos + 2 + extra_len]
        pos += 2 + extra_len

    return bytes(out), replaced, count


def translate_string_table(data: bytes):
    pos = 0
    out = bytearray()
    replaced = 0
    for _ in range(16):
        if pos + 2 > len(data):
            break
        n, = struct.unpack_from("<H", data, pos)
        pos += 2
        if n > 0:
            s = data[pos : pos + n * 2].decode("utf-16le")
            pos += n * 2
            if s in STRING_TRANSLATIONS:
                s = STRING_TRANSLATIONS[s]
                replaced += 1
            enc = s.encode("utf-16le")
            out += struct.pack("<H", len(enc) // 2) + enc
        else:
            out += b"\x00\x00"
    return bytes(out), replaced


def get_first_code_section_range(data: bytes):
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    nsec, = struct.unpack_from("<H", data, pe + 6)
    opt_sz, = struct.unpack_from("<H", data, pe + 20)
    sec_off = pe + 24 + opt_sz
    for i in range(nsec):
        o = sec_off + i * 40
        name = data[o : o + 8].rstrip(b"\x00").decode("ascii", "ignore")
        _, _, rsz, raw = struct.unpack_from("<IIII", data, o + 8)
        if name == ".text":
            return raw, raw + rsz
    raise ValueError("未找到 .text 节")


def find_exact_utf16_in_range(data: bytes, text: str, lo: int, hi: int):
    pat = b"\x00\x00" + text.encode("utf-16le") + b"\x00\x00"
    hits = []
    pos = lo
    while True:
        idx = data.find(pat, pos, hi)
        if idx == -1:
            break
        str_off = idx + 2
        if str_off % 2 == 0:
            hits.append(str_off)
        pos = idx + 2
    return hits


def patch_inplace_strings(path: str):
    """在 .text 常量区内对唯一命中的下拉框 UTF-16LE 字符串执行原地等长/更短替换。"""
    buf = bytearray(open(path, "rb").read())
    lo, hi = get_first_code_section_range(buf)
    replaced = 0
    already = 0
    skipped = []
    for en, zh in INPLACE_TRANSLATIONS.items():
        en_b = en.encode("utf-16le")
        zh_b = zh.encode("utf-16le")
        if len(zh_b) > len(en_b):
            skipped.append(f"{en} (译文超长)")
            continue
        hits = find_exact_utf16_in_range(buf, en, lo, hi)
        if len(hits) == 1:
            off = hits[0]
            buf[off : off + len(en_b)] = zh_b + b"\x00" * (len(en_b) - len(zh_b))
            replaced += 1
        elif len(hits) == 0:
            zh_hits = find_exact_utf16_in_range(buf, zh, lo, hi)
            if zh_hits:
                already += 1
            else:
                skipped.append(f"{en} (未找到)")
        else:
            skipped.append(f"{en} (多重命中:{len(hits)})")

    if replaced > 0:
        with open(path, "wb") as f:
            f.write(buf)
    return replaced, already, skipped


def verify_ax(path: str):
    hmod = k32.LoadLibraryExW(path, None, LOAD_LIBRARY_AS_DATAFILE_EX)
    if not hmod:
        raise RuntimeError(f"LoadLibraryExW failed: {ctypes.get_last_error()}")
    try:
        dlg = get_res(hmod, RT_DIALOG, 102)
        if not dlg:
            raise RuntimeError("Missing RT_DIALOG #102")
        dlg_ver, sig = struct.unpack_from("<HH", dlg, 0)
        assert dlg_ver == 1 and sig == 0xFFFF
        _, _, style, count, _, _, _, _ = struct.unpack_from("<IIIHhhhh", dlg, 4)
        pos = 26
        for _ in range(3):
            _, _, pos = read_sz_or_ord(dlg, pos)
        if style & 0x40:
            pos += 6
            _, _, pos = read_sz_or_ord(dlg, pos)
        texts = []
        for _ in range(count):
            pos = (pos + 3) & ~3
            pos += 24
            _, _, pos = read_sz_or_ord(dlg, pos)
            txt, _, pos = read_sz_or_ord(dlg, pos)
            extra, = struct.unpack_from("<H", dlg, pos)
            pos += 2 + extra
            if txt:
                texts.append(txt)

        st = get_res(hmod, RT_STRING, 7)
        if not st:
            raise RuntimeError("Missing RT_STRING #7")
        spos = 0
        strings = []
        for _ in range(16):
            if spos + 2 > len(st):
                break
            n, = struct.unpack_from("<H", st, spos)
            spos += 2
            if n:
                strings.append(st[spos : spos + n * 2].decode("utf-16le"))
                spos += n * 2

        missing_en = [en for en in DIALOG_TRANSLATIONS if en in texts]
        present_zh = [zh for zh in DIALOG_TRANSLATIONS.values() if zh in texts]
    finally:
        k32.FreeLibrary(hmod)

    raw = open(path, "rb").read()
    lo, hi = get_first_code_section_range(raw)
    dd_ok = sum(1 for zh in INPLACE_TRANSLATIONS.values() if find_exact_utf16_in_range(raw, zh, lo, hi))
    dd_rem = [en for en in INPLACE_TRANSLATIONS if find_exact_utf16_in_range(raw, en, lo, hi)]

    print(
        f"Verify OK: dialog={len(present_zh)}/{len(DIALOG_TRANSLATIONS)}, "
        f"strings={strings}, dropdowns={dd_ok}/{len(INPLACE_TRANSLATIONS)}"
    )
    if missing_en:
        print("WARNING untranslated dialog:", missing_en)
    if dd_rem:
        print("WARNING untranslated dropdowns:", dd_rem)
    return 1 if (missing_en or dd_rem) else 0


def patch_file(src: str, out_path: str):
    hmod = k32.LoadLibraryExW(src, None, LOAD_LIBRARY_AS_DATAFILE_EX)
    if not hmod:
        raise RuntimeError(f"无法读取 {src} (err={ctypes.get_last_error()})")
    try:
        dlg_raw = get_res(hmod, RT_DIALOG, 102)
        str_raw = get_res(hmod, RT_STRING, 7)
    finally:
        k32.FreeLibrary(hmod)

    if not dlg_raw or not str_raw:
        raise RuntimeError("未找到 RT_DIALOG #102 或 RT_STRING #7，可能不是有效的 MPC Video Renderer 文件")

    new_dlg, dlg_rep, dlg_cnt = translate_dialog_ex(dlg_raw)
    new_str, str_rep = translate_string_table(str_raw)

    if out_path != src:
        shutil.copy2(src, out_path)

    hupd = k32.BeginUpdateResourceW(out_path, False)
    if not hupd:
        raise RuntimeError(f"无法写入 {out_path} (err={ctypes.get_last_error()})，请先关闭 PotPlayer/MPC")

    ok1 = k32.UpdateResourceW(hupd, make_int_resource(RT_DIALOG), make_int_resource(102), LANG_EN_US, new_dlg, len(new_dlg))
    ok2 = k32.UpdateResourceW(hupd, make_int_resource(RT_STRING), make_int_resource(7), LANG_EN_US, new_str, len(new_str))
    if not (ok1 and ok2):
        err = ctypes.get_last_error()
        k32.EndUpdateResourceW(hupd, True)
        raise RuntimeError(f"UpdateResourceW 失败 (err={err})")
    if not k32.EndUpdateResourceW(hupd, False):
        raise RuntimeError(f"EndUpdateResourceW 失败 (err={ctypes.get_last_error()})")

    dd_rep, dd_already, dd_skip = patch_inplace_strings(out_path)
    print(
        f"Patched {out_path}: dialog {dlg_rep}/{dlg_cnt}, string table {str_rep}, "
        f"dropdowns {dd_rep} replaced ({dd_already} already)"
    )
    if dd_skip:
        print("  dropdown skipped:", dd_skip)
    return verify_ax(out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--out")
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    if args.verify:
        sys.exit(verify_ax(args.target))
    sys.exit(patch_file(args.target, args.out or args.target))


if __name__ == "__main__":
    main()
