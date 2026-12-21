#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pe_brand.py — 山海之间 / Shanhai Between Windows PE branding tool (stdlib only).

Stamps a proper product identity into packaged Windows executables by editing their
Win32 resource section in place (through a temp copy + atomic replace):

  * RT_VERSION (16)  — full VS_VERSION_INFO: VS_FIXEDFILEINFO (0.9.0.0 encoded as
                       FileVersionMS=0x00000009, LS=0x00000000) + StringFileInfo 040904b0
                       (CompanyName / FileDescription / FileVersion / InternalName /
                       LegalCopyright / OriginalFilename / ProductName / ProductVersion)
                       + VarFileInfo Translation (0x0409, 0x04B0).
                       Old RT_VERSION resources (any id / language) are removed first.
  * RT_GROUP_ICON (14) + RT_ICON (3) — every frame of the given multi-size .ico is copied
                       verbatim into RT_ICON #1..#N (BMP/DIB frames stay DIB, the 256 px PNG
                       frame stays PNG — Windows Vista+ accepts PNG icon frames), and the
                       group is rebuilt as GRPICONDIR + GRPICONDIRENTRY. All pre-existing
                       icon groups/icons are deleted, so the UE default icon cannot leak
                       through. The lowest existing group id is reused when present
                       (otherwise #1); icon/group/version language is 0x0409 (en-US).
  * Everything else (RT_MANIFEST, RT_RCDATA, ...) is left untouched.

The tool only uses the Python standard library (ctypes -> Win32):
BeginUpdateResourceW / UpdateResourceW / EndUpdateResourceW, EnumResource*W,
FindResourceExW / LoadResource / LockResource / SizeofResource, LoadLibraryExW
(LOAD_LIBRARY_AS_DATAFILE | LOAD_LIBRARY_AS_IMAGE_RESOURCE — never executes code),
plus version.dll GetFileVersionInfo* / VerQueryValueW for independent read-back
verification.

Safety:
  * The target exe is never modified in place while being written: a temp copy in the
    same directory is updated, verified by reading it back, then os.replace()d over the
    target.  EndUpdateResourceW(h, FALSE) commits; on any exception the update handle is
    discarded with EndUpdateResourceW(h, TRUE) and the temp file is removed.
  * If anything fails, the original exe is untouched and the exit code is non-zero.
  * No code is executed from the target PE; resources are inspected as data only.
  * If code signing is added later, run this tool BEFORE signing (resource edits
    invalidate Authenticode signatures).

Usage:
    python tools/win/pe_brand.py --exe <path> --ico <app.ico> --version 0.9.0 \
        --product "山海之间 / Shanhai Between" --company "Shanhai Workshop" \
        --copyright "© 2026 Shanhai Workshop" [--desc "..."] [--role auto|launcher|game]

    # several files, role/FileDescription auto-detected from the path/name:
    python tools/win/pe_brand.py --exe out\\Windows\\Shanhai.exe \
        --exe out\\Windows\\Shanhai\\Binaries\\Win64\\Shanhai.exe --ico app.ico

    # read-only verification against the expected values (no writes):
    python tools/win/pe_brand.py --verify --exe <path> --ico app.ico --version 0.9.0

Exit codes: 0 = all exes branded and verified (or verify-only passed); 1 = any failure.
"""
from __future__ import annotations

import argparse
import ctypes
import hashlib
import os
import re
import shutil
import struct
import sys
import time
from ctypes import wintypes

TOOL_VERSION = "1.0.0"

# Resource types / languages.
RT_ICON = 3
RT_GROUP_ICON = 14
RT_VERSION = 16
LANG_EN_US = 0x0409          # MAKELANGID(LANG_ENGLISH, SUBLANG_ENGLISH_US)
CODEPAGE_UNICODE = 0x04B0    # 1200 (Unicode)
STRING_TABLE_KEY = "%04x%04x" % (LANG_EN_US, CODEPAGE_UNICODE)  # "040904b0"

# FileOS / FileType constants used in VS_FIXEDFILEINFO.
VOS_NT_WINDOWS32 = 0x00040004
VFT_APP = 0x00000001
VFT2_UNKNOWN = 0x00000000
VS_FFI_SIGNATURE = 0xFEEF04BD
VS_FFI_STRUCVERSION = 0x00010000
VS_FFI_FILEFLAGSMASK = 0x0000003F

# Defaults (kept in sync with package.ps1 and unreal/Config/DefaultGame.ini).
DEFAULT_VERSION = "0.9.0"
DEFAULT_PRODUCT = "山海之间 / Shanhai Between"
DEFAULT_COMPANY = "Shanhai Workshop"
DEFAULT_COPYRIGHT = "© 2026 Shanhai Workshop"
DEFAULT_INTERNAL_NAME = "Shanhai"
DESC_LAUNCHER = "山海之间 · 启动器"
DESC_GAME = "山海之间 · 公路与运河模拟"

# Verification compares the version string keys as well; order here is the write order.
VERSION_STRING_KEYS = [
    "CompanyName",
    "FileDescription",
    "FileVersion",
    "InternalName",
    "LegalCopyright",
    "OriginalFilename",
    "ProductName",
    "ProductVersion",
]

LOAD_LIBRARY_AS_DATAFILE = 0x00000002
LOAD_LIBRARY_AS_IMAGE_RESOURCE = 0x00000020


class BrandError(RuntimeError):
    """Any expected, user-facing failure (bad input, Win32 error, failed verification)."""


# ---------------------------------------------------------------------------
# Win32 bindings (kernel32 / version)
# ---------------------------------------------------------------------------
_k32 = ctypes.WinDLL("kernel32", use_last_error=True)
_ver = ctypes.WinDLL("version", use_last_error=True)

ENUMRESNAMEPROC = ctypes.WINFUNCTYPE(
    wintypes.BOOL, wintypes.HMODULE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p
)
ENUMRESLANGPROC = ctypes.WINFUNCTYPE(
    wintypes.BOOL, wintypes.HMODULE, ctypes.c_void_p, ctypes.c_void_p, wintypes.WORD, ctypes.c_void_p
)
ENUMRESTYPEPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMODULE, ctypes.c_void_p, ctypes.c_void_p)

_k32.BeginUpdateResourceW.argtypes = [wintypes.LPCWSTR, wintypes.BOOL]
_k32.BeginUpdateResourceW.restype = wintypes.HANDLE
_k32.UpdateResourceW.argtypes = [
    wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, wintypes.WORD, ctypes.c_void_p, wintypes.DWORD,
]
_k32.UpdateResourceW.restype = wintypes.BOOL
_k32.EndUpdateResourceW.argtypes = [wintypes.HANDLE, wintypes.BOOL]
_k32.EndUpdateResourceW.restype = wintypes.BOOL

_k32.LoadLibraryExW.argtypes = [wintypes.LPCWSTR, wintypes.HANDLE, wintypes.DWORD]
_k32.LoadLibraryExW.restype = wintypes.HMODULE
_k32.FreeLibrary.argtypes = [wintypes.HMODULE]
_k32.FreeLibrary.restype = wintypes.BOOL
_k32.EnumResourceTypesW.argtypes = [wintypes.HMODULE, ENUMRESTYPEPROC, ctypes.c_void_p]
_k32.EnumResourceTypesW.restype = wintypes.BOOL
_k32.EnumResourceNamesW.argtypes = [wintypes.HMODULE, ctypes.c_void_p, ENUMRESNAMEPROC, ctypes.c_void_p]
_k32.EnumResourceNamesW.restype = wintypes.BOOL
_k32.EnumResourceLanguagesW.argtypes = [
    wintypes.HMODULE, ctypes.c_void_p, ctypes.c_void_p, ENUMRESLANGPROC, ctypes.c_void_p,
]
_k32.EnumResourceLanguagesW.restype = wintypes.BOOL
_k32.FindResourceExW.argtypes = [wintypes.HMODULE, ctypes.c_void_p, ctypes.c_void_p, wintypes.WORD]
_k32.FindResourceExW.restype = ctypes.c_void_p
_k32.LoadResource.argtypes = [wintypes.HMODULE, ctypes.c_void_p]
_k32.LoadResource.restype = ctypes.c_void_p
_k32.LockResource.argtypes = [ctypes.c_void_p]
_k32.LockResource.restype = ctypes.c_void_p
_k32.SizeofResource.argtypes = [wintypes.HMODULE, ctypes.c_void_p]
_k32.SizeofResource.restype = wintypes.DWORD

_ver.GetFileVersionInfoSizeW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(wintypes.DWORD)]
_ver.GetFileVersionInfoSizeW.restype = wintypes.DWORD
_ver.GetFileVersionInfoW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p]
_ver.GetFileVersionInfoW.restype = wintypes.BOOL
_ver.VerQueryValueW.argtypes = [
    ctypes.c_void_p, wintypes.LPCWSTR, ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(wintypes.UINT),
]
_ver.VerQueryValueW.restype = wintypes.BOOL


def _winerr() -> str:
    err = ctypes.get_last_error()
    try:
        return "Win32 error %d: %s" % (err, ctypes.FormatError(err).strip())
    except Exception:
        return "Win32 error %d" % err


# Resource identifiers: integers are passed as the low word of lpType/lpName, strings as pointers.
def _decode_res_id(value):
    """Win32 resource id (int or pointer passed as c_void_p) -> ('int', n) / ('str', s)."""
    if value is None or value == 0:
        return ("int", 0)
    if value < 0x10000:
        return ("int", int(value))
    return ("str", ctypes.wstring_at(value))


def _res_ref(ref):
    """('int', n) / ('str', s) -> ctypes value suitable for a c_void_p parameter."""
    kind, value = ref
    if kind == "int":
        return ctypes.c_void_p(int(value))
    return ctypes.cast(ctypes.c_wchar_p(value), ctypes.c_void_p)


def _ref_label(ref) -> str:
    kind, value = ref
    return ("#%d" % value) if kind == "int" else repr(value)


# ---------------------------------------------------------------------------
# Resource helpers (read-only mapping as datafile; never executes the PE)
# ---------------------------------------------------------------------------
class MappedResources:
    """Context manager: lists / reads resources of a PE without running it."""

    def __init__(self, path: str):
        self.path = os.path.abspath(path)
        self.h = None

    def __enter__(self):
        self.h = _k32.LoadLibraryExW(
            self.path, None, LOAD_LIBRARY_AS_DATAFILE | LOAD_LIBRARY_AS_IMAGE_RESOURCE
        )
        if not self.h:
            raise BrandError("无法以数据文件方式加载 %s（%s）" % (self.path, _winerr()))
        return self

    def __exit__(self, exc_type, exc, tb):
        if self.h:
            _k32.FreeLibrary(self.h)
            self.h = None
        return False

    def list_types(self):
        types = []

        def on_type(hmod, typ, lparam):
            types.append(_decode_res_id(typ))
            return True

        cb = ENUMRESTYPEPROC(on_type)
        if not _k32.EnumResourceTypesW(self.h, cb, None):
            raise BrandError("EnumResourceTypesW 失败（%s）" % _winerr())
        return types

    def list_names(self, type_ref):
        names = []
        tref = _res_ref(type_ref)

        def on_name(hmod, typ, name, lparam):
            names.append(_decode_res_id(name))
            return True

        cb = ENUMRESNAMEPROC(on_name)
        if not _k32.EnumResourceNamesW(self.h, tref, cb, None):
            raise BrandError("EnumResourceNamesW(%s) 失败（%s）" % (_ref_label(type_ref), _winerr()))
        return names

    def list_langs(self, type_ref, name_ref):
        langs = []
        tref = _res_ref(type_ref)
        nref = _res_ref(name_ref)

        def on_lang(hmod, typ, name, lang, lparam):
            langs.append(int(lang or 0))
            return True
        cb = ENUMRESLANGPROC(on_lang)
        if not _k32.EnumResourceLanguagesW(self.h, tref, nref, cb, None):
            raise BrandError(
                "EnumResourceLanguagesW(%s, %s) 失败（%s）"
                % (_ref_label(type_ref), _ref_label(name_ref), _winerr())
            )
        return langs

    def collect(self, type_ids):
        """Return {type_int: [(name_ref, [langs...]), ...]} for the requested integer types."""
        out = {}
        for tid in type_ids:
            tref = ("int", int(tid))
            items = []
            for name_ref in self.list_names(tref):
                items.append((name_ref, self.list_langs(tref, name_ref)))
            if items:
                out[int(tid)] = items
        return out

    def read(self, tid: int, name_ref, lang: int) -> bytes:
        tref = _res_ref(("int", int(tid)))
        nref = _res_ref(name_ref)
        rs = _k32.FindResourceExW(self.h, tref, nref, wintypes.WORD(lang))
        if not rs:
            raise BrandError(
                "FindResourceExW(%d, %s, 0x%04x) 失败（%s）"
                % (tid, _ref_label(name_ref), lang, _winerr())
            )
        size = int(_k32.SizeofResource(self.h, rs))
        ptr = _k32.LoadResource(self.h, rs)
        if not ptr:
            raise BrandError("LoadResource(%d, %s) 失败（%s）" % (tid, _ref_label(name_ref), _winerr()))
        locked = _k32.LockResource(ptr)
        if not locked and size:
            raise BrandError("LockResource 失败（%s）" % _winerr())
        return ctypes.string_at(locked, size) if size else b""


# ---------------------------------------------------------------------------
# ICO parsing / GRPICONDIR building
# ---------------------------------------------------------------------------
def parse_ico(path: str):
    """Parse a multi-size .ico -> list of frame dicts (dir bytes + raw payload kept verbatim)."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError as e:
        raise BrandError("无法读取图标文件 %s: %s" % (path, e))
    if len(data) < 6:
        raise BrandError("图标文件过短: %s" % path)
    reserved, img_type, count = struct.unpack_from("<HHH", data, 0)
    if reserved != 0 or img_type != 1 or count == 0:
        raise BrandError("不是有效的 ICO（reserved=%d type=%d count=%d）: %s" % (reserved, img_type, count, path))
    if 6 + 16 * count > len(data):
        raise BrandError("ICO 目录被截断: %s" % path)
    frames = []
    seen = set()
    for i in range(count):
        w, h, color_count, rsv, planes, bpp, size, offset = struct.unpack_from("<BBBBHHII", data, 6 + 16 * i)
        if size == 0 or offset + size > len(data):
            raise BrandError("ICO 第 %d 帧越界（offset=%d size=%d）: %s" % (i, offset, size, path))
        if (w, h) in seen:
            raise BrandError("ICO 含重复尺寸 %dx%d: %s" % (w or 256, h or 256, path))
        seen.add((w, h))
        payload = data[offset:offset + size]
        kind = "png" if payload.startswith(b"\x89PNG\r\n\x1a\n") else "dib"
        frames.append({
            "index": i,
            "w_byte": w,
            "h_byte": h,
            "width": w or 256,
            "height": h or 256,
            "color_count": color_count,
            "reserved": rsv,
            "planes": planes,
            "bpp": bpp,
            "size": size,
            "offset": offset,
            "kind": kind,
            "data": payload,
            "sha256": hashlib.sha256(payload).hexdigest(),
        })
    return frames


def build_group_icon(frames, first_icon_id: int = 1) -> bytes:
    """GRPICONDIR + GRPICONDIRENTRY[N] (RT_GROUP_ICON payload); frame payloads go to RT_ICON."""
    out = bytearray(struct.pack("<HHH", 0, 1, len(frames)))
    for i, fr in enumerate(frames):
        out += struct.pack(
            "<BBBBHHIH",
            fr["w_byte"], fr["h_byte"], fr["color_count"], 0,
            fr["planes"] or 1, fr["bpp"] or 32, fr["size"], first_icon_id + i,
        )
    return bytes(out)


def parse_group_icon(blob: bytes):
    """Inverse of build_group_icon -> (count, [entry dicts])."""
    if len(blob) < 6:
        raise BrandError("GRPICONDIR 过短（%d 字节）" % len(blob))
    reserved, img_type, count = struct.unpack_from("<HHH", blob, 0)
    if reserved != 0 or img_type != 1:
        raise BrandError("GRPICONDIR 头部非法（reserved=%d type=%d）" % (reserved, img_type))
    if len(blob) != 6 + 14 * count:
        raise BrandError("GRPICONDIR 长度不符：期望 %d，实际 %d" % (6 + 14 * count, len(blob)))
    entries = []
    for i in range(count):
        w, h, color_count, rsv, planes, bpp, size, nid = struct.unpack_from("<BBBBHHIH", blob, 6 + 14 * i)
        entries.append({
            "w_byte": w, "h_byte": h, "color_count": color_count, "planes": planes,
            "bpp": bpp, "size": size, "nid": nid,
        })
    return count, entries


# ---------------------------------------------------------------------------
# VS_VERSION_INFO builder (layout mirrors rc.exe output; verified against version.dll)
# ---------------------------------------------------------------------------
def _pad4(raw: bytes) -> bytes:
    return raw + b"\x00" * (-len(raw) % 4)


def parse_version(text: str):
    """'0.9.0' -> dict with 4 numeric parts, fixed-file 32-bit halves and display strings."""
    if not isinstance(text, str):
        raise BrandError("版本号必须是字符串")
    raw = text.strip()
    if not re.match(r"^\d+(\.\d+){0,3}$", raw):
        raise BrandError("版本号格式非法（需 1–4 段数字，例如 0.9.0 / 0.9.0.0）: %r" % text)
    nums = [int(x) for x in raw.split(".")]
    for n in nums:
        if not 0 <= n <= 0xFFFF:
            raise BrandError("版本号每段必须在 0..65535 之间: %r" % text)
    parts = (nums + [0, 0, 0, 0])[:4]
    major, minor, patch, build = parts
    return {
        "raw": raw,
        "parts": parts,
        "file_string": "%d.%d.%d.%d" % tuple(parts),    # FileVersion string table value: 0.9.0.0
        "product_string": raw,                         # ProductVersion string table value: 0.9.0
        "file_ms": (major << 16) | minor,
        "file_ls": (patch << 16) | build,
    }


def build_fixed_file_info(ver) -> bytes:
    return struct.pack(
        "<13I",
        VS_FFI_SIGNATURE,
        VS_FFI_STRUCVERSION,
        ver["file_ms"], ver["file_ls"],                # dwFileVersionMS / LS       (e.g. 0.9.0.0)
        ver["file_ms"], ver["file_ls"],                # dwProductVersionMS / LS
        VS_FFI_FILEFLAGSMASK,
        0,                                             # dwFileFlags
        VOS_NT_WINDOWS32,
        VFT_APP,
        VFT2_UNKNOWN,
        0, 0,                                          # dwFileDateMS / LS
    )


def _build_version_string(key: str, value: str) -> bytes:
    key_raw = (key + "\x00").encode("utf-16le")
    val_raw = (value + "\x00").encode("utf-16le")
    w_value_len = len(value) + 1                       # in UTF-16 words, terminator included (rc.exe convention)
    head = struct.pack("<HHH", 0, w_value_len, 1) + key_raw
    head = _pad4(head)                                 # Value starts on a DWORD boundary from the node start
    body = head + val_raw
    # Per rc.exe: a String's wLength does not include trailing padding; parent aligns the next node.
    return struct.pack("<HHH", len(body), w_value_len, 1) + head[6:] + val_raw


def _build_string_table(strings) -> bytes:
    key_raw = (STRING_TABLE_KEY + "\x00").encode("utf-16le")
    head = _pad4(struct.pack("<HHH", 0, 0, 1) + key_raw)
    children = b""
    for key, value in strings:
        children = _pad4(children + _build_version_string(key, value))
    total = len(head) + len(children)
    return struct.pack("<HHH", total, 0, 1) + head[6:] + children


def _build_string_file_info(strings) -> bytes:
    key_raw = ("StringFileInfo\x00").encode("utf-16le")
    head = _pad4(struct.pack("<HHH", 0, 0, 1) + key_raw)
    child = _pad4(_build_string_table(strings))
    total = len(head) + len(child)
    return struct.pack("<HHH", total, 0, 1) + head[6:] + child


def _build_var_file_info() -> bytes:
    key_raw = ("VarFileInfo\x00").encode("utf-16le")
    head = _pad4(struct.pack("<HHH", 0, 0, 1) + key_raw)
    # Var: "Translation" = { WORD languageID; WORD codePage; }
    tr_key = ("Translation\x00").encode("utf-16le")
    tr_head = _pad4(struct.pack("<HHH", 0, 4, 0) + tr_key)
    tr_val = struct.pack("<HH", LANG_EN_US, CODEPAGE_UNICODE)
    var = struct.pack("<HHH", len(tr_head) + len(tr_val), 4, 0) + tr_head[6:] + tr_val
    total = len(head) + len(var)
    return struct.pack("<HHH", total, 0, 1) + head[6:] + var


def build_version_resource(ver, strings) -> bytes:
    """Assemble the full RT_VERSION payload (VS_VERSION_INFO)."""
    root_key = ("VS_VERSION_INFO\x00").encode("utf-16le")
    root_head = _pad4(struct.pack("<HHH", 0, 52, 0) + root_key)
    fixed = build_fixed_file_info(ver)
    sfi = _pad4(_build_string_file_info(strings))
    vfi = _pad4(_build_var_file_info())
    total = len(root_head) + len(fixed) + len(sfi) + len(vfi)
    return struct.pack("<HHH", total, 52, 0) + root_head[6:] + fixed + sfi + vfi


# ---------------------------------------------------------------------------
# Independent read-back: version.dll + resource enumeration + PE header checks
# ---------------------------------------------------------------------------
def read_version_info(path: str):
    """Read VS_VERSION_INFO through version.dll (the same source FileVersionInfo uses)."""
    apath = os.path.abspath(path)
    handle = wintypes.DWORD(0)
    size = int(_ver.GetFileVersionInfoSizeW(apath, ctypes.byref(handle)))
    if not size:
        raise BrandError("GetFileVersionInfoSizeW 失败（%s）" % _winerr())
    buf = ctypes.create_string_buffer(size)
    if not _ver.GetFileVersionInfoW(apath, 0, size, ctypes.cast(buf, ctypes.c_void_p)):
        raise BrandError("GetFileVersionInfoW 失败（%s）" % _winerr())
    base = ctypes.cast(buf, ctypes.c_void_p)

    def query(sub: str):
        ptr = ctypes.c_void_p()
        length = wintypes.UINT(0)
        if not _ver.VerQueryValueW(base, sub, ctypes.byref(ptr), ctypes.byref(length)):
            return None
        return ptr.value, int(length.value)

    out = {"translations": [], "fixed": None, "strings": {}}
    r = query("\\VarFileInfo\\Translation")
    if r and r[0]:
        pairs = max(1, (r[1] if r[1] >= 4 else 4) // 4)
        raw = ctypes.string_at(r[0], pairs * 4)
        out["translations"] = [struct.unpack_from("<HH", raw, i * 4) for i in range(pairs)]
    r = query("\\")
    if r and r[0]:
        raw = ctypes.string_at(r[0], 52)
        vals = struct.unpack("<13I", raw)
        names = ["signature", "struc_version", "file_ms", "file_ls", "product_ms", "product_ls",
                 "file_flags_mask", "file_flags", "file_os", "file_type", "file_subtype",
                 "file_date_ms", "file_date_ls"]
        out["fixed"] = dict(zip(names, vals))
    tables = out["translations"] or [(LANG_EN_US, CODEPAGE_UNICODE)]
    for langid, codepage in tables:
        prefix = "\\StringFileInfo\\%04x%04x\\" % (langid, codepage)
        for key in VERSION_STRING_KEYS:
            r = query(prefix + key)
            if r and r[0]:
                out["strings"].setdefault(key, ctypes.wstring_at(r[0]))
    return out


def check_pe(path: str) -> dict:
    """Lightweight structural PE check (DOS/NT headers, optional header, section table bounds)."""
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        head = f.read(0x40)
        if len(head) < 0x40 or head[:2] != b"MZ":
            raise BrandError("不是 PE 文件（缺少 MZ 头）")
        pe_off = struct.unpack_from("<I", head, 0x3C)[0]
        if pe_off <= 0 or pe_off + 24 > size:
            raise BrandError("e_lfanew 越界（%d）" % pe_off)
        f.seek(pe_off)
        nt = f.read(24)
        if nt[:4] != b"PE\x00\x00":
            raise BrandError("缺少 PE\\0\\0 签名")
        machine, nsec, timestamp, _, _, opt_size, characteristics = struct.unpack_from("<HHIIIHH", nt, 4)
        if nsec == 0 or nsec > 96 or opt_size < 2:
            raise BrandError("COFF 头异常（sections=%d, optional=%d）" % (nsec, opt_size))
        f.seek(pe_off + 24)
        opt = f.read(opt_size)
        if len(opt) != opt_size:
            raise BrandError("可选头被截断")
        magic = struct.unpack_from("<H", opt, 0)[0]
        if magic == 0x20B:
            arch = {0x8664: "PE32+ x64", 0xAA64: "PE32+ ARM64"}.get(machine, "PE32+ (machine=0x%04x)" % machine)
        elif magic == 0x10B:
            arch = {0x014C: "PE32 x86", 0x01C4: "PE32 ARM"}.get(machine, "PE32 (machine=0x%04x)" % machine)
        else:
            raise BrandError("未知可选头 magic 0x%04x" % magic)
        sec_off = pe_off + 24 + opt_size
        f.seek(sec_off)
        secraw = f.read(40 * nsec)
        if len(secraw) != 40 * nsec:
            raise BrandError("节表被截断")
        names = []
        for i in range(nsec):
            raw_name = secraw[i * 40:i * 40 + 8].rstrip(b"\x00")
            name = raw_name.decode("latin-1", "replace")
            vsize, vaddr, rsize, rptr = struct.unpack_from("<IIII", secraw, i * 40 + 8)
            if rsize and (rptr < 0 or rptr + rsize > size):
                raise BrandError("节 %s 原始数据越界（ptr=%d size=%d file=%d）" % (name, rptr, rsize, size))
            names.append(name)
        if not any(n == ".rsrc" for n in names):
            raise BrandError("PE 中找不到 .rsrc 资源节")
    return {
        "size": size,
        "machine": machine,
        "magic": magic,
        "arch": arch,
        "sections": nsec,
        "section_names": names,
    }


def _fmt_fixed(fixed) -> str:
    def v4(ms, ls):
        return "%d.%d.%d.%d" % ((ms >> 16) & 0xFFFF, ms & 0xFFFF, (ls >> 16) & 0xFFFF, ls & 0xFFFF)
    return "%s (MS=0x%08x LS=0x%08x)" % (v4(fixed["file_ms"], fixed["file_ls"]), fixed["file_ms"], fixed["file_ls"])


def verify_exe(path: str, expected: dict, ico_frames=None, ico_path=None, verbose=True) -> list:
    """Verify one branded PE; raise BrandError on any mismatch. Returns info dict for reporting."""
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise BrandError("文件不存在: %s" % path)
    pe = check_pe(path)
    vi = read_version_info(path)
    problems = []

    exp_fixed = {
        "signature": VS_FFI_SIGNATURE,
        "struc_version": VS_FFI_STRUCVERSION,
        "file_ms": expected["ver"]["file_ms"],
        "file_ls": expected["ver"]["file_ls"],
        "product_ms": expected["ver"]["file_ms"],
        "product_ls": expected["ver"]["file_ls"],
        "file_flags_mask": VS_FFI_FILEFLAGSMASK,
        "file_flags": 0,
        "file_os": VOS_NT_WINDOWS32,
        "file_type": VFT_APP,
        "file_subtype": VFT2_UNKNOWN,
        "file_date_ms": 0,
        "file_date_ls": 0,
    }
    if vi["fixed"] is None:
        problems.append("version.dll 读不到 VS_FIXEDFILEINFO")
    else:
        for k, want in exp_fixed.items():
            got = vi["fixed"].get(k)
            if got != want:
                problems.append("fixed.%s 期望 0x%08x，实际 %s" % (k, want, ("0x%08x" % got) if got is not None else None))
    for key in VERSION_STRING_KEYS:
        want = expected["strings"][key]
        got = vi["strings"].get(key)
        if got != want:
            problems.append("字符串 %s 期望 %r，实际 %r" % (key, want, got))
    if (LANG_EN_US, CODEPAGE_UNICODE) not in vi["translations"]:
        problems.append("VarFileInfo Translation 缺少 (0x0409, 0x04b0)，实际 %r" % (vi["translations"],))
    if verbose:
        if vi["fixed"] is not None:
            print("[brand] 版本 %s: FileVersion=%s ProductVersion=%s fixed=%s ProductName=%r CompanyName=%r FileDescription=%r LegalCopyright=%r OriginalFilename=%r InternalName=%r"
                  % (os.path.basename(path), vi["strings"].get("FileVersion"), vi["strings"].get("ProductVersion"),
                     _fmt_fixed(vi["fixed"]), vi["strings"].get("ProductName"), vi["strings"].get("CompanyName"),
                     vi["strings"].get("FileDescription"), vi["strings"].get("LegalCopyright"),
                     vi["strings"].get("OriginalFilename"), vi["strings"].get("InternalName")), flush=True)

    info = {"pe": pe, "version": vi, "icon": None}
    # ---- icon verification
    with MappedResources(path) as mapped:
        allres = mapped.collect((RT_ICON, RT_GROUP_ICON, RT_VERSION))
        groups = allres.get(RT_GROUP_ICON, [])
        icons = allres.get(RT_ICON, [])
        versions = allres.get(RT_VERSION, [])
        # RT_VERSION: exactly one, integer id 1, en-US
        if len(versions) != 1 or versions[0][0] != ("int", 1) or versions[0][1] != [LANG_EN_US]:
            problems.append("RT_VERSION 资源应仅为 #1[0x0409]，实际 %r" % ([( _ref_label(n), [hex(l) for l in ls]) for n, ls in versions],))
        # groups: exactly one, en-US
        if len(groups) != 1 or groups[0][1] != [LANG_EN_US]:
            problems.append("RT_GROUP_ICON 应仅有 1 个组 [0x0409]，实际 %r" % ([( _ref_label(n), [hex(l) for l in ls]) for n, ls in groups],))
        else:
            g_ref = groups[0][0]
            g_blob = mapped.read(RT_GROUP_ICON, g_ref, LANG_EN_US)
            try:
                g_count, g_entries = parse_group_icon(g_blob)
            except BrandError as e:
                problems.append("RT_GROUP_ICON 解析失败: %s" % e)
                g_count, g_entries = 0, []
            icon_map = {}
            for nref, langs in icons:
                if nref[0] != "int":
                    problems.append("出现非整数 RT_ICON 名称: %s" % _ref_label(nref))
                    continue
                if langs != [LANG_EN_US]:
                    problems.append("RT_ICON %s 语言异常: %r" % (_ref_label(nref), [hex(l) for l in langs]))
                icon_map[nref[1]] = mapped.read(RT_ICON, nref, LANG_EN_US)
            ids = sorted(icon_map)
            if ico_frames is not None:
                n = len(ico_frames)
                if g_count != n:
                    problems.append("GRPICONDIR 帧数 %d != ICO 帧数 %d" % (g_count, n))
                if ids != list(range(1, n + 1)):
                    problems.append("RT_ICON id 应为 #1..#%d，实际 %r" % (n, ids))
                want_gid = expected.get("group_id")
                if want_gid is not None and g_ref != ("int", want_gid):
                    problems.append("RT_GROUP_ICON id 期望 #%s，实际 %s" % (want_gid, _ref_label(g_ref)))
                for i, fr in enumerate(ico_frames):
                    if i < len(g_entries):
                        ge = g_entries[i]
                        if (ge["w_byte"], ge["h_byte"]) != (fr["w_byte"], fr["h_byte"]):
                            problems.append("组条目 #%d 尺寸字节 %dx%d != ICO %dx%d"
                                            % (i + 1, ge["w_byte"], ge["h_byte"], fr["w_byte"], fr["h_byte"]))
                        if ge["size"] != fr["size"]:
                            problems.append("组条目 #%d bytesInRes %d != ICO %d" % (i + 1, ge["size"], fr["size"]))
                        if ge["nid"] != i + 1:
                            problems.append("组条目 #%d nId %d != %d" % (i + 1, ge["nid"], i + 1))
                        if (ge["planes"] or 1) != (fr["planes"] or 1) or (ge["bpp"] or 32) != (fr["bpp"] or 32):
                            problems.append("组条目 #%d planes/bpp 不匹配" % (i + 1))
                    got = icon_map.get(i + 1)
                    if got is None:
                        problems.append("缺少 RT_ICON #%d" % (i + 1))
                    elif got != fr["data"]:
                        problems.append("RT_ICON #%d 数据与 ICO 第 %d 帧不一致（期望 %d B sha256=%s，实际 %d B sha256=%s）"
                                        % (i + 1, i + 1, fr["size"], fr["sha256"][:16], len(got), hashlib.sha256(got).hexdigest()[:16]))
            else:
                if g_count != len(ids):
                    problems.append("GRPICONDIR 帧数 %d != RT_ICON 数 %d" % (g_count, len(ids)))
            info["icon"] = {
                "group_ref": g_ref,
                "group_bytes": len(g_blob),
                "group_sha256": hashlib.sha256(g_blob).hexdigest(),
                "frame_count": g_count,
                "sizes": [e["w_byte"] or 256 for e in g_entries],
                "icon_ids": ids,
                "kinds": [fr["kind"] for fr in ico_frames] if ico_frames is not None else None,
            }
            if verbose and not problems:
                sizes = "/".join(str(x) for x in info["icon"]["sizes"])
                png_sizes = [str(fr["width"]) for fr in ico_frames if fr["kind"] == "png"] if ico_frames is not None else []
                print("[brand] 图标 %s: %d 帧 [%s] group=%s lang=0x%04x RT_ICON=#%s..#%s%s group_sha256=%s"
                      % (os.path.basename(path), g_count, sizes, _ref_label(g_ref), LANG_EN_US,
                         ids[0] if ids else "-", ids[-1] if ids else "-",
                         (" (%s=PNG)" % "/".join(png_sizes)) if png_sizes else "",
                         info["icon"]["group_sha256"][:16]), flush=True)
    if verbose and not problems:
        print("[brand] PE %s: OK %s machine=0x%04x sections=%d (%s) size=%d bytes; 资源经 LoadLibraryEx(AS_DATAFILE) 读取正常"
              % (os.path.basename(path), pe["arch"], pe["machine"], pe["sections"], ",".join(pe["section_names"]), pe["size"]), flush=True)
    if problems:
        raise BrandError("校验失败 %s:\n  - %s" % (path, "\n  - ".join(problems)))
    return info


# ---------------------------------------------------------------------------
# Branding one exe
# ---------------------------------------------------------------------------
def resolve_role(exe: str, role_arg: str) -> str:
    if role_arg in ("launcher", "game"):
        return role_arg
    base = os.path.basename(exe).lower()
    parent = os.path.basename(os.path.dirname(os.path.abspath(exe))).lower()
    # Root bootstrap stub: Windows\Shanhai.exe (not under Binaries\Win64).
    if base == "shanhai.exe" and parent != "win64":
        return "launcher"
    return "game"


def build_expected(exe: str, args, primary_group_id=None) -> dict:
    role = resolve_role(exe, args.role)
    if args.desc is not None:
        desc = args.desc
    else:
        desc = DESC_LAUNCHER if role == "launcher" else DESC_GAME
    original_filename = args.original_filename or os.path.basename(exe)
    ver = parse_version(args.version)
    strings = {
        "CompanyName": args.company,
        "FileDescription": desc,
        "FileVersion": ver["file_string"],
        "InternalName": args.internal_name,
        "LegalCopyright": args.copyright,
        "OriginalFilename": original_filename,
        "ProductName": args.product,
        "ProductVersion": ver["product_string"],
    }
    return {"role": role, "desc": desc, "ver": ver, "strings": strings, "group_id": primary_group_id}


def _validate_meta(args):
    for label, value in (("--product", args.product), ("--company", args.company),
                         ("--copyright", args.copyright), ("--internal-name", args.internal_name)):
        if not value or not value.strip():
            raise BrandError("%s 不能为空" % label)
    if args.desc is not None and not args.desc.strip():
        raise BrandError("--desc 不能为空字符串")
    for label, value in (("--product", args.product), ("--company", args.company),
                         ("--copyright", args.copyright), ("--desc", args.desc or ""),
                         ("--internal-name", args.internal_name)):
        if "\x00" in value:
            raise BrandError("%s 不能包含 NUL 字符" % label)
    for value in (args.product, args.company, args.copyright, args.desc or "", args.internal_name):
        if len(value) > 300:
            raise BrandError("版本资源字符串过长（上限 300 字符）: %r" % value[:40])


def _copy_retry(src, dst):
    for attempt in range(4):
        try:
            shutil.copy2(src, dst)
            return
        except OSError as e:
            if attempt == 3:
                raise BrandError("复制临时副本失败 %s -> %s: %s" % (src, dst, e))
            time.sleep(0.25)


def _replace_retry(src, dst):
    for attempt in range(8):
        try:
            os.replace(src, dst)
            return
        except PermissionError as e:
            if attempt == 7:
                raise BrandError("替换目标 exe 失败（文件被占用/无权限？）%s: %s" % (dst, e))
            time.sleep(0.3)


def brand_exe(exe: str, args, ico_frames, verbose=True) -> dict:
    """Brand one exe through an atomic temp copy. Returns verification info; raises BrandError."""
    exe = os.path.abspath(exe)
    if not os.path.isfile(exe):
        raise BrandError("目标 exe 不存在: %s" % exe)
    if not os.access(exe, os.W_OK):
        raise BrandError("目标 exe 不可写: %s" % exe)
    orig_size = os.path.getsize(exe)

    # 1) Inspect existing resources before touching anything (datafile mapping only).
    with MappedResources(exe) as mapped:
        old = mapped.collect((RT_ICON, RT_GROUP_ICON, RT_VERSION))
    old_groups = old.get(RT_GROUP_ICON, [])
    old_icons = old.get(RT_ICON, [])
    old_versions = old.get(RT_VERSION, [])
    group_ids = sorted(int(n[1]) for n, _ in old_groups if n[0] == "int")
    primary_group_id = group_ids[0] if group_ids else 1
    expected = build_expected(exe, args, primary_group_id)

    # 2) Build the new payloads.
    ver_blob = build_version_resource(expected["ver"], [(k, expected["strings"][k]) for k in VERSION_STRING_KEYS])
    group_blob = build_group_icon(ico_frames, first_icon_id=1)

    tmp = "%s.brandtmp-%d" % (exe, os.getpid())
    if os.path.exists(tmp):
        try:
            os.remove(tmp)
        except OSError:
            pass
    _copy_retry(exe, tmp)
    h = None
    committed = False
    try:
        # 3) Open update handle on the temp copy (keep all unrelated resources).
        h = _k32.BeginUpdateResourceW(tmp, False)
        if not h:
            raise BrandError("BeginUpdateResourceW 失败（%s）" % _winerr())

        def update(tid, name_ref, lang, data=None):
            # name_ref: ('int', n) -> c_void_p(n); ('str', s) -> pointer to UTF-16 string
            if name_ref[0] == "int":
                nref = ctypes.c_void_p(int(name_ref[1]))
            else:
                wname = ctypes.c_wchar_p(name_ref[1])
                nref = ctypes.cast(wname, ctypes.c_void_p)
            tref = ctypes.c_void_p(int(tid))
            if data is None:
                ok = _k32.UpdateResourceW(h, tref, nref, wintypes.WORD(lang), None, 0)
            else:
                buf = ctypes.c_char_p(data)
                ok = _k32.UpdateResourceW(h, tref, nref, wintypes.WORD(lang), ctypes.cast(buf, ctypes.c_void_p), len(data))
            if not ok:
                raise BrandError(
                    "UpdateResourceW 失败（type=%d name=%s lang=0x%04x, %s）"
                    % (tid, _ref_label(name_ref), lang, "delete" if data is None else "%d bytes" % len(data))
                    + "（%s）" % _winerr()
                )

        # 3a) Delete every old icon/group/version resource (all names, all languages).
        for nref, langs in old_icons:
            for lang in langs:
                update(RT_ICON, nref, lang, None)
        for nref, langs in old_groups:
            for lang in langs:
                update(RT_GROUP_ICON, nref, lang, None)
        for nref, langs in old_versions:
            for lang in langs:
                update(RT_VERSION, nref, lang, None)

        # 3b) Write the new icon frames, group and version resource.
        for i, fr in enumerate(ico_frames):
            update(RT_ICON, ("int", i + 1), LANG_EN_US, fr["data"])
        update(RT_GROUP_ICON, ("int", primary_group_id), LANG_EN_US, group_blob)
        update(RT_VERSION, ("int", 1), LANG_EN_US, ver_blob)
        h_keep = h

        # 4) Commit atomically (EndUpdateResource(FALSE)); on failure try to discard.
        ok = _k32.EndUpdateResourceW(h_keep, False)
        if not ok:
            err = _winerr()
            _k32.EndUpdateResourceW(h_keep, True)  # best-effort rollback of the temp copy
            h = None
            raise BrandError("EndUpdateResourceW(commit) 失败（%s）" % err)
        h = None
        committed = True

        # 5) Verify the temp copy thoroughly (version.dll + resource bytes + PE headers) before replacing.
        info = verify_exe(tmp, expected, ico_frames=ico_frames, verbose=False)

        # 6) Atomic replace of the real target.
        _replace_retry(tmp, exe)
        final_size = os.path.getsize(exe)
        if verbose:
            print("[brand] 写入 %s (%s, %d B -> %d B) -> version %s"
                  % (exe, expected["role"], orig_size, final_size, expected["ver"]["raw"]), flush=True)
            print("[brand] 版本 %s: FileVersion=%s ProductVersion=%s fixed=%s ProductName=%r CompanyName=%r FileDescription=%r LegalCopyright=%r OriginalFilename=%r InternalName=%r"
                  % (os.path.basename(exe), info["version"]["strings"].get("FileVersion"),
                     info["version"]["strings"].get("ProductVersion"), _fmt_fixed(info["version"]["fixed"]),
                     info["version"]["strings"].get("ProductName"), info["version"]["strings"].get("CompanyName"),
                     info["version"]["strings"].get("FileDescription"), info["version"]["strings"].get("LegalCopyright"),
                     info["version"]["strings"].get("OriginalFilename"), info["version"]["strings"].get("InternalName")), flush=True)
            ic = info["icon"]
            print("[brand] 图标 %s: %d 帧 [%s] group=%s lang=0x%04x RT_ICON=#%s..#%s%s group_sha256=%s"
                  % (os.path.basename(exe), ic["frame_count"], "/".join(str(x) for x in ic["sizes"]),
                     _ref_label(ic["group_ref"]), LANG_EN_US, ic["icon_ids"][0], ic["icon_ids"][-1],
                     (" (%s=PNG)" % "/".join(str(fr["width"]) for fr in ico_frames if fr["kind"] == "png")) if any(fr["kind"] == "png" for fr in ico_frames) else "",
                     ic["group_sha256"][:16]), flush=True)
            pe = info["pe"]
            print("[brand] PE %s: OK %s machine=0x%04x sections=%d (%s) size=%d bytes; 资源经 LoadLibraryEx(AS_DATAFILE) 读取正常"
                  % (os.path.basename(exe), pe["arch"], pe["machine"], pe["sections"], ",".join(pe["section_names"]), pe["size"]), flush=True)
            print("[brand] 校验 %s: PASS (FileVersion=%s / ProductVersion=%s / 图标 %d 帧与 ICO 逐字节一致 / PE 头与资源正常)"
                  % (os.path.basename(exe), expected["ver"]["file_string"], expected["ver"]["product_string"], ic["frame_count"]), flush=True)
        info["role"] = expected["role"]
        info["ver"] = expected["ver"]
        info["orig_size"] = orig_size
        info["final_size"] = final_size
        return info
    except BaseException:
        if h:
            try:
                _k32.EndUpdateResourceW(h, True)
            except Exception:
                pass
        raise
    finally:
        if not committed and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------
def build_parser():
    ap = argparse.ArgumentParser(
        prog="pe_brand.py",
        description="山海之间 / Shanhai Between PE branding: write RT_VERSION + RT_GROUP_ICON/RT_ICON via Win32 UpdateResourceW.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "examples:\n"
            "  python tools/win/pe_brand.py --exe out/Windows/Shanhai.exe --ico app.ico --role launcher\n"
            "  python tools/win/pe_brand.py --exe a.exe --exe b.exe --ico app.ico --version 0.9.0\n"
            "  python tools/win/pe_brand.py --verify --exe out/Windows/Shanhai.exe --ico app.ico --role launcher\n"
        ),
    )
    ap.add_argument("exes", nargs="*", metavar="EXE", help="target exe(s); same as repeated --exe")
    ap.add_argument("--exe", dest="exe_opts", action="append", default=[], metavar="PATH", help="target exe (repeatable)")
    ap.add_argument("--ico", default=None, metavar="PATH", help="multi-size .ico to embed (required unless only checking version? recommended)")
    ap.add_argument("--version", default=DEFAULT_VERSION, help="version number, 1-4 numeric parts (default %s)" % DEFAULT_VERSION)
    ap.add_argument("--product", default=DEFAULT_PRODUCT, help="ProductName (default: %(default)s)")
    ap.add_argument("--company", default=DEFAULT_COMPANY, help="CompanyName (default: %(default)s)")
    ap.add_argument("--copyright", default=DEFAULT_COPYRIGHT, help="LegalCopyright (default: %(default)s)")
    ap.add_argument("--internal-name", default=DEFAULT_INTERNAL_NAME, help="InternalName (default: %(default)s)")
    ap.add_argument("--original-filename", default=None, help="OriginalFilename (default: target exe basename)")
    ap.add_argument("--desc", default=None, help="FileDescription; default by role: launcher %r / game %r" % (DESC_LAUNCHER, DESC_GAME))
    ap.add_argument("--role", choices=("auto", "launcher", "game"), default="auto",
                    help="auto (default) = root Shanhai.exe (not under Win64) is the launcher, everything else is the game")
    ap.add_argument("--verify", action="store_true", help="read-only: verify the target(s) against the expected values, never write")
    ap.add_argument("--quiet", action="store_true", help="suppress per-file detail lines (warnings/errors and the final summary are still printed)")
    ap.add_argument("--version-tool", action="version", version="pe_brand.py " + TOOL_VERSION)
    return ap


def _collect_exes(args):
    exes = []
    for path in list(args.exe_opts) + list(args.exes):
        apath = os.path.abspath(path)
        if apath not in exes:
            exes.append(apath)
    return exes


def _setup_stdio():
    for stream in (sys.stdout, sys.stderr):
        try:
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(errors="backslashreplace")
        except Exception:
            pass


def main(argv=None) -> int:
    _setup_stdio()
    ap = build_parser()
    args = ap.parse_args(argv)
    if args.ico is not None:
        args.ico = os.path.abspath(args.ico)

    exes = _collect_exes(args)
    if not exes:
        ap.error("至少需要一个 --exe <path>（或位置参数 EXE）")
    try:
        _validate_meta(args)
        parse_version(args.version)  # fail fast on a bad version, even in verify mode
        ico_frames = None
        if args.ico is not None:
            ico_frames = parse_ico(args.ico)
            for fr in ico_frames:
                if fr["size"] > 16 * 1024 * 1024:
                    raise BrandError("ICO 帧过大（%d B，上限 16 MiB）: %s" % (fr["size"], args.ico))
        elif not args.verify:
            raise BrandError("缺少 --ico（写入模式必须提供图标）；仅校验版本可用 --verify 且不传 --ico")

        if args.verify:
            failures = []
            for exe in exes:
                try:
                    expected = build_expected(exe, args, None)
                    if ico_frames is not None:
                        # verify-only: accept whichever single group id the file carries (normally the primary id).
                        with MappedResources(exe) as mapped:
                            groups = mapped.collect((RT_GROUP_ICON,)).get(RT_GROUP_ICON, [])
                        if len(groups) == 1 and groups[0][0][0] == "int":
                            expected["group_id"] = groups[0][0][1]
                        else:
                            expected["group_id"] = None
                    if not args.quiet:
                        print("[brand] 校验 %s (%s, verify-only 只读，不写入)" % (exe, expected["role"]), flush=True)
                    verify_exe(exe, expected, ico_frames=ico_frames, verbose=not args.quiet)
                    if not args.quiet:
                        print("[brand] 校验 %s: PASS (version %s / 图标 %s 帧 / PE 正常)"
                              % (os.path.basename(exe), expected["ver"]["raw"], len(ico_frames) if ico_frames is not None else "未指定"), flush=True)
                except BrandError as e:
                    failures.append((exe, str(e)))
                    print("[brand] 校验 %s: FAIL — %s" % (exe, e), file=sys.stderr, flush=True)
            if failures:
                print("[brand] 校验失败: %d/%d 个 exe 未通过" % (len(failures), len(exes)), file=sys.stderr, flush=True)
                return 1
            print("[brand] 校验通过: %d/%d 个 exe 全部符合预期（version %s）" % (len(exes), len(exes), args.version), flush=True)
            return 0

        # ---- write mode
        ok_count = 0
        failures = []
        for exe in exes:
            if not args.quiet:
                expected_role = resolve_role(exe, args.role)
                print("[brand] 开始: %s (role=%s, version %s)" % (exe, expected_role, args.version), flush=True)
            try:
                brand_exe(exe, args, ico_frames, verbose=not args.quiet)
                ok_count += 1
            except BrandError as e:
                failures.append((exe, str(e)))
                print("[brand] 失败 %s: %s" % (exe, e), file=sys.stderr, flush=True)
        if failures:
            print("[brand] 失败: %d/%d 个 exe 未完成品牌化（原文件未被破坏；详见上方错误）" % (len(failures), len(exes)), file=sys.stderr, flush=True)
            return 1
        print("[brand] 完成: %d/%d 个 exe 已写入版本 %s + 图标并通过回读校验" % (ok_count, len(exes), args.version), flush=True)
        return 0
    except BrandError as e:
        print("[brand] 错误: %s" % e, file=sys.stderr, flush=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
