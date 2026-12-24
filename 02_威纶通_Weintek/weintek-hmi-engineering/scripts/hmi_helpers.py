# -*- coding: utf-8 -*-
"""Reusable helpers for Weintek EasyBuilder Pro (.emtp) engineering with Siemens S7-1200/G2/1500."""
from __future__ import annotations
import copy
import io
import numpy as np
from PIL import Image
from emtp_toolkit import EmtpDocument
from emtp_toolkit.objects import CDrawObject, PART_WINDOW_BG, _compute_label_xy
from emtp_toolkit.subsystems import CDataFormat, WtkPlcAddress


def s7_bit_addr(db: int, byte: int, bit: int) -> str:
    """Weintek driver 477 DBnBit (reg_type=111) wire address string."""
    return str(db * 100000 + byte * 10 + bit)


def s7_real_addr(db: int, byte: int) -> str:
    """Weintek driver 477 DBDn (reg_type=105) wire address string."""
    return str(db * 10000 + byte)


def configure_s7_477_port(port, ip: str, tcp_port: int = 102) -> None:
    """Configure Siemens S7-1200/G2/1500 (driver_id=477) port parameters verified against real G2 V4.1 PLC.
    Avoids emtp_toolkit set_ip_endpoint() ip_dwords bug that causes 'Device No Response'.
    """
    octets = [int(x.strip()) & 0xFF for x in ip.split(".")]
    assert len(octets) == 4, f"Invalid IPv4: {ip!r}"
    port.driver_id = 477
    port.interface_type = 3
    port.serial_mode = 0x7F
    port.data_bits = 0xFF
    port.parity = 1
    port.turnaround_pairs = [(0, octets[0]), (0, octets[1]), (0, octets[2]), (0, octets[3])]
    port.baud_rate_code = int(tcp_port) & 0xFFFF
    port.com_port_no = 0
    port.ip_dwords = [10, 0, 0, 0]
    port.max_read_words_80 = 1
    port.timeout_and_retry = 5
    port.block_pack_interval = 100
    port.max_rw_gap = 128
    port.s7_symbolic_flag = 0


def make_vector_circle_lamp(
    rect: tuple[int, int, int, int],
    fill_color: int,
    db: int,
    byte: int,
    bit: int,
    plc_name: str = "PLC1",
) -> CDrawObject:
    """Create a conditional-visibility CDrawObject circle (dyn_mode_byte=19: hidden when OFF, visible when ON).
    Standard colors: Blue=16711680 (REMOTE), Green=65280 (RUNING), Red=255 (FAULT / FAULT_LOCK).
    """
    c = CDrawObject.make_ellipse(*rect, fill_color=fill_color, border_color=0, line_width=1)
    c.base.state_colors = [(fill_color, 0), (15790320, 16711680), (15790320, 16711680)]
    c.base.line_attrs = (1, 0, 0)
    c.tail_ver = 2
    c.dyn_flags = 0
    c.dyn_mode_byte = 19
    c.dyn_addr = WtkPlcAddress(
        plc_name=plc_name,
        reg_code=111,
        address=s7_bit_addr(db, byte, bit),
        is_tag=0,
        tag_name="",
        flag_28=0,
        flag_29=0,
        flag_32=2,
        extra_u16=None,
    )
    return c


def make_tri_lamp(
    rect: tuple[int, int, int, int],
    remote: tuple[int, int, int],
    running: tuple[int, int, int],
    fault_lock: tuple[int, int, int],
    plc_name: str = "PLC1",
) -> list[CDrawObject]:
    """Build 3-layer stacked main-screen vector circle lamp (Blue=REMOTE, Green=RUNING, Red=FAULT_LOCK)."""
    return [
        make_vector_circle_lamp(rect, 16711680, *remote, plc_name=plc_name),
        make_vector_circle_lamp(rect, 65280, *running, plc_name=plc_name),
        make_vector_circle_lamp(rect, 255, *fault_lock, plc_name=plc_name),
    ]


def set_popup_position(window_slot, x: int, y: int) -> None:
    """Set actual EBPro popup (X, Y) coordinates stored in PART_WINDOW_BG state_labels[0]."""
    bg = next((o for o in window_slot.all_objects if getattr(o, "part_type", -1) == PART_WINDOW_BG), None)
    if bg is None or not bg.base.state_labels:
        raise RuntimeError(f"Window {window_slot.slot_index} missing PART_WINDOW_BG state_labels")
    bg.base.state_labels[0].label_x = int(x)
    bg.base.state_labels[0].label_y = int(y)


def center_popup(window_slot, screen_w: int = 1024, work_top: int = 50, work_bottom: int = 515) -> tuple[int, int]:
    """Center a popup window within the usable screen work area."""
    px = max(0, (screen_w - window_slot.width) // 2)
    py = max(work_top, work_top + ((work_bottom - work_top) - window_slot.height) // 2)
    set_popup_position(window_slot, px, py)
    return (px, py)


def bind_bit_widget(
    tmpl,
    rect: tuple[int, int, int, int],
    db: int,
    byte: int,
    bit: int,
    labels: list[str] | None = None,
    font_size: int = 13,
    plc_name: str = "PLC1",
):
    """Clone a template bit switch/lamp, bind cleanly to DBnBit (clearing residual tags), and recenter labels."""
    c = copy.deepcopy(tmpl)
    c.base.rect = rect
    if hasattr(c, "wtk_rect") and c.wtk_rect:
        c.wtk_rect = rect
    val = s7_bit_addr(db, byte, bit)
    for idx, s in enumerate(c.slots):
        if idx in (0, 1) and (idx == 0 or (s.device_name and s.device_name != "Local HMI")):
            s.device_name = plc_name
            s.reg_type = 111
            s.address_str = val
            s.data_width = 1
            s.tag_type = 0
            s.tag_name = ""
    if labels is not None and c.base.state_labels:
        for i, txt in enumerate(labels):
            if i < len(c.base.state_labels):
                lbl = c.base.state_labels[i]
                lbl.text = txt
                lbl.font_size = font_size
                lx, ly = _compute_label_xy(rect, txt, font_size, 1)
                lbl.label_x = lx
                lbl.label_y = ly
    return c


def to_industrial_silver(raw_bytes: bytes, lift_dark: bool = False) -> bytes:
    """Convert any PNG/BMP equipment sprite to cool industrial silver-grey while preserving transparency."""
    img = Image.open(io.BytesIO(raw_bytes))
    orig_fmt = (img.format or "PNG").upper()
    has_alpha = img.mode in ("RGBA", "LA", "PA") or ("transparency" in img.info)
    arr = np.array(img.convert("RGBA"), dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    if lift_dark:
        lum = np.where(lum < 235, np.clip(lum * 0.65 + 78.0, 0, 240), lum)
    nr = np.clip(lum * 0.96, 0, 255)
    ng = np.clip(lum * 0.99, 0, 255)
    nb = np.clip(lum * 1.03, 0, 255)
    out = np.stack([nr, ng, nb, a], axis=-1).astype(np.uint8)
    buf = io.BytesIO()
    if orig_fmt == "BMP" and not has_alpha:
        Image.fromarray(out[:, :, :3], "RGB").save(buf, format="BMP")
    else:
        Image.fromarray(out, "RGBA").save(buf, format="PNG")
    return buf.getvalue()


def straighten_lines(doc: EmtpDocument, window_ids: list[int] | None = None) -> int:
    """Fix 1-2px slanted horizontal/vertical CDrawObject lines (y2=y1+1 -> y2=y1)."""
    fixed = 0
    for w in doc.list_windows():
        if window_ids is not None and w.slot_index not in window_ids:
            continue
        for o in w.all_objects:
            if isinstance(o, CDrawObject) and o.base.obj_type == 2:
                x1, y1, x2, y2 = o.base.rect
                if abs(y2 - y1) <= 2 and y2 != y1:
                    o.base.rect = (x1, y1, x2, y1)
                    fixed += 1
                elif abs(x2 - x1) <= 2 and x2 != x1:
                    o.base.rect = (x1, y1, x1, y2)
                    fixed += 1
    return fixed


def make_datalog_float32_channels(names: list[str]) -> list[CDataFormat]:
    """Build Weintek EBPro 32-bit Float datalog channels (data_type=6, word_or_frac=11).
    NOTE: emtp_toolkit defaults word_or_frac=1 which EBPro displays as '32-bit Unsigned' instead of '32-bit Float'!
    """
    return [CDataFormat(nm, data_type=6, word_or_frac=11, flags_10=0) for nm in names]


def audit_hmi(emtp_path: str, plc_db_sizes: dict[int, int] | None = None) -> list[str]:
    """Run pre-delivery checks on a Weintek S7-1200/G2/1500 .emtp project."""
    doc = EmtpDocument.load(emtp_path)
    issues: list[str] = []

    # 1. Check PLC1 port parameters
    p1 = next((p for p in doc.ports if p.driver_id == 477), None)
    if p1 is None:
        issues.append("No driver_id=477 (Siemens S7-1200/1500) PLC port found.")
    else:
        if p1.ip_dwords != [10, 0, 0, 0] or p1.com_port_no != 0:
            issues.append(f"PLC port {p1.device_name} has risky ip_dwords={p1.ip_dwords} or com_port_no={p1.com_port_no} (expected [10,0,0,0] and 0).")

    # 2. Check windows: PART_WINDOW_BG, crooked lines, residual tags, address bounds
    for w in doc.list_windows():
        if w.slot_index < 10 or w.slot_index >= 50:
            continue
        has_bg = any(getattr(o, "part_type", -1) == PART_WINDOW_BG for o in w.all_objects)
        if not has_bg:
            issues.append(f"Win {w.slot_index} ({w.title}) missing PART_WINDOW_BG (will render black!).")
        for i, o in enumerate(w.all_objects):
            if isinstance(o, CDrawObject) and o.base.obj_type == 2:
                x1, y1, x2, y2 = o.base.rect
                if (0 < abs(y2 - y1) <= 2) or (0 < abs(x2 - x1) <= 2):
                    issues.append(f"Win {w.slot_index}[{i}] has slightly crooked line {o.base.rect}.")
            da = getattr(o, "dyn_addr", None)
            if da and da.plc_name not in ("", "Local HMI"):
                if da.is_tag or da.tag_name:
                    issues.append(f"Win {w.slot_index}[{i}] CDrawObject has residual tag {da.tag_name!r}.")
            for si, sl in enumerate(getattr(o, "slots", []) or []):
                if sl.device_name not in ("", "Local HMI"):
                    if sl.tag_type or sl.tag_name:
                        issues.append(f"Win {w.slot_index}[{i}].slot[{si}] has residual tag {sl.tag_name!r}.")
                    if plc_db_sizes and sl.reg_type in (111, 105):
                        a = int(sl.address_str)
                        if sl.reg_type == 111:
                            db, byte, sz = a // 100000, (a % 100000) // 10, 1
                        else:
                            db, byte, sz = a // 10000, a % 10000, max(sl.data_width, 4)
                        if db not in plc_db_sizes or byte + sz > plc_db_sizes[db]:
                            issues.append(f"Win {w.slot_index}[{i}].slot[{si}] OOB DB{db}.{byte}+{sz} (PLC size={plc_db_sizes.get(db)}).")

    # 3. Check Datalog float32 channels (DBDn reg_code=105 must use word_or_frac=11, not 1)
    for di, dl in enumerate(doc.datalogs or []):
        if dl.addrs and dl.addrs[0].reg_code == 105:
            for ci, ch in enumerate(dl.channels or []):
                if ch.data_type == 6 and ch.word_or_frac != 11:
                    issues.append(
                        f"Datalog[{di}].ch[{ci}] ({ch.channel_name}) has word_or_frac={ch.word_or_frac} "
                        f"(renders as 32-bit Unsigned in EBPro; must be 11 for 32-bit Float)."
                    )
    return issues
