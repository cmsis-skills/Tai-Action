#!/usr/bin/env python3
"""
tae-pinmap-parser (Spec2Struct-Parser)
解析非标准化硬件引脚需求 Excel 文件，输出强类型校验的嵌套 JSON。

Usage:
    tae-pinmap-parser input.xlsx                  # 输出到 ./input.json
    tae-pinmap-parser input.xlsx /tmp             # 输出到 /tmp/input.json
    tae-pinmap-parser input.xlsx /tmp -o out.json # 输出到 /tmp/out.json
    tae-pinmap-parser input.xlsx --no-images      # 不提取嵌入图片

Pipeline: 读取Excel → ffill → 清洗 → 分组 → Pydantic校验 → JSON输出
"""

import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Optional

from openpyxl import load_workbook
from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, TwoCellAnchor, AbsoluteAnchor
from openpyxl.utils import get_column_letter
from pydantic import BaseModel, field_validator


# ──────────────────────────────────────────────
# 判空工具
# ──────────────────────────────────────────────

def _is_empty(val) -> bool:
    """判断值是否为空（None 或 NaN）。"""
    if val is None:
        return True
    if isinstance(val, float) and val != val:  # NaN check without pandas
        return True
    return False


# ──────────────────────────────────────────────
# Pydantic v2 数据模型
# ──────────────────────────────────────────────

def _nan_to_none(v):
    """Convert NaN to None for Pydantic compatibility."""
    if _is_empty(v):
        return None
    return v


class ImageInfo(BaseModel):
    """图片元数据"""
    filename: str
    cell: Optional[str] = None
    anchor_type: Optional[str] = None
    format: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


class PinConfig(BaseModel):
    """基础引脚配置"""
    ID: Optional[int] = None
    Pin_Function: str
    IO_Index: Optional[str] = None
    Pin_Number: Optional[int] = None
    DMA_Enabled: Optional[bool] = None
    Role: Optional[str] = None
    images: Optional[list[ImageInfo]] = None

    @field_validator('ID', 'Pin_Number', mode='before')
    @classmethod
    def coerce_nan_int(cls, v):
        v = _nan_to_none(v)
        if v is None:
            return None
        return int(v)

    @field_validator('IO_Index', 'Role', 'Pin_Function', mode='before')
    @classmethod
    def coerce_nan_str(cls, v):
        v = _nan_to_none(v)
        if v is None:
            return v
        return str(v).strip()

    @field_validator('DMA_Enabled', mode='before')
    @classmethod
    def coerce_nan_bool(cls, v):
        v = _nan_to_none(v)
        if v is None:
            return None
        return bool(v)


class HRPWMConfig(PinConfig):
    """HRPWM 引脚，额外包含频率"""
    Frequency_Hz: Optional[int] = None

    @field_validator('Frequency_Hz', mode='before')
    @classmethod
    def coerce_nan_freq(cls, v):
        v = _nan_to_none(v)
        if v is None:
            return None
        return int(v)


class ADCConfig(PinConfig):
    """ADC 引脚"""
    pass


class CommPin(BaseModel):
    """通讯协议中的单个引脚"""
    Pin_Function: str
    IO_Index: Optional[str] = None
    Pin_Number: Optional[int] = None

    @field_validator('Pin_Number', mode='before')
    @classmethod
    def coerce_nan_int(cls, v):
        v = _nan_to_none(v)
        if v is None:
            return None
        return int(v)

    @field_validator('IO_Index', 'Pin_Function', mode='before')
    @classmethod
    def coerce_nan_str(cls, v):
        v = _nan_to_none(v)
        if v is None:
            return v
        return str(v).strip()


class CommunicationConfig(BaseModel):
    """通讯协议簇"""
    Protocol: str
    Instance: Optional[str] = None
    Pins: list[CommPin]
    Baud_Rate: Optional[int] = None
    Role: Optional[str] = None

    @field_validator('Baud_Rate', mode='before')
    @classmethod
    def coerce_nan_rate(cls, v):
        v = _nan_to_none(v)
        if v is None:
            return None
        return int(v)


class TimerCaptureConfig(PinConfig):
    """定时器捕获引脚"""
    pass


class GPIOConfig(PinConfig):
    """GPIO 引脚，含方向"""
    Direction: Optional[str] = None


class SystemConfig(PinConfig):
    """系统引脚 (NRST, BOOT, EMU, OSC)"""
    Category: str


class Subsystems(BaseModel):
    Actuation_HRPWM: list[HRPWMConfig] = []
    Sensing_ADC: list[ADCConfig] = []
    Communication_and_Storage: list[CommunicationConfig] = []
    Sensing_Timer: list[TimerCaptureConfig] = []
    GPIO_Output: list[GPIOConfig] = []
    GPIO_Input: list[GPIOConfig] = []
    System: list[SystemConfig] = []


class ChipPinSpec(BaseModel):
    Chip_Model: str
    Subsystems: Subsystems


# ──────────────────────────────────────────────
# 数据清洗工具函数
# ──────────────────────────────────────────────

def parse_rate(val) -> Optional[int]:
    """解析混合单位的波特率/频率值。

    支持: '10Khz'→10000, '100KHZ'→100000, '30KHZ'→30000,
          '115200'→115200, '250Kbps'→250000
    """
    if _is_empty(val):
        return None
    s = str(val).strip()
    if not s:
        return None
    m = re.match(r'^([\d.]+)\s*(KHZ|KBPS|KBP|HZ|BPS)?$', s, re.IGNORECASE)
    if not m:
        return None
    num = float(m.group(1))
    unit = (m.group(2) or '').upper()
    if unit.startswith('K'):
        num *= 1000
    return int(num)


def clean_string(val) -> Optional[str]:
    """清理字符串中的不可见字符和多余空格。"""
    if _is_empty(val):
        return None
    s = str(val).strip()
    # 将换行符替换为逗号+空格
    s = re.sub(r'\s*\n\s*', ', ', s)
    # 合并多余空格
    s = re.sub(r'\s+', ' ', s)
    return s if s else None


def to_optional_int(val) -> Optional[int]:
    """将值转为可选整数。"""
    if _is_empty(val):
        return None
    try:
        return int(val)
    except (TypeError, ValueError):
        return None


def to_bool(val) -> bool:
    """将 DMA 列值转为 bool。"""
    if _is_empty(val):
        return False
    return val == 1.0 or val == 1


# ──────────────────────────────────────────────
# 模块名归一化映射
# ──────────────────────────────────────────────

MODULE_MAP = {
    'ADC': 'ADC',
    'HRPWM': 'HRPWM',
    'COM_UART': 'COM_UART',
    'COM_SPI0': 'COM_SPI0',
    'CAN': 'CAN',
    'NRST': 'NRST',
    'BOOT': 'BOOT',
    'TIMER捕获': 'TIMER_CAPTURE',
    'GPIO': 'GPIO',
    'EMU': 'EMU',
    'OSC': 'OSC',
}


def normalize_module(val) -> Optional[str]:
    """归一化模块名，统一大小写。"""
    if _is_empty(val):
        return None
    s = str(val).strip().upper()
    # 特殊处理含中文的模块名
    raw = str(val).strip()
    if raw in MODULE_MAP:
        return MODULE_MAP[raw]
    if s in MODULE_MAP:
        return MODULE_MAP[s]
    # 尝试大写键匹配
    for k, v in MODULE_MAP.items():
        if k.upper() == s:
            return v
    return s


# ──────────────────────────────────────────────
# 图片提取与关联
# ──────────────────────────────────────────────

def _extract_images(ws, images_dir: Path) -> list[dict]:
    """从 worksheet 提取所有图片到 images_dir。"""
    if not ws._images:
        return []

    images_dir.mkdir(parents=True, exist_ok=True)
    results = []

    for idx, image in enumerate(ws._images):
        anchor = image.anchor
        info = {
            'filename': None,
            'cell': None, 'row': None, 'col': None,
            'anchor_type': None,
            'format': image.format,
            'width': image.width, 'height': image.height,
        }

        if isinstance(anchor, (OneCellAnchor, TwoCellAnchor)):
            r, c = anchor._from.row, anchor._from.col  # 0-based
            info['row'] = r
            info['col'] = c
            info['cell'] = f"{get_column_letter(c + 1)}{r + 1}"
            info['anchor_type'] = 'one_cell' if isinstance(anchor, OneCellAnchor) else 'two_cell'
        elif isinstance(anchor, AbsoluteAnchor):
            info['anchor_type'] = 'absolute'
        elif isinstance(anchor, str):
            info['cell'] = anchor
            info['anchor_type'] = 'string'

        filename = f"img_{idx}.{image.format}"
        (images_dir / filename).write_bytes(image._data())
        info['filename'] = filename
        results.append(info)

    return results


def _associate_images(rows: list[dict], image_infos: list[dict]) -> None:
    """将图片按行号关联到数据行（原地修改 rows）。"""
    for img in image_infos:
        if img['row'] is None:
            continue
        # openpyxl anchor row 0-based，header 是 row=0，数据从 row=1 开始
        # rows 列表索引 = anchor.row - 1
        data_idx = img['row'] - 1
        if 0 <= data_idx < len(rows):
            rows[data_idx].setdefault('_images', []).append(img)


def _build_image_infos(row: dict) -> Optional[list[ImageInfo]]:
    """从行数据中提取 ImageInfo 列表（如有图片）。"""
    raw_images = row.get('_images')
    if not raw_images:
        return None
    return [ImageInfo(
        filename=img['filename'],
        cell=img.get('cell'),
        anchor_type=img.get('anchor_type'),
        format=img.get('format'),
        width=img.get('width'),
        height=img.get('height'),
    ) for img in raw_images]


# ──────────────────────────────────────────────
# 数据读取与清洗管道
# ──────────────────────────────────────────────

def read_and_clean(input_path: str, images_dir: Path | None = None
                   ) -> tuple[list[dict], str, list[dict]]:
    """一次性打开 Excel，读取表格数据和图片。

    Returns:
        (rows, chip_model, image_infos)
        - rows: list[dict]，每行一个 dict，键与原 DataFrame 列对应
        - chip_model: str
        - image_infos: list[dict]，图片元数据
    """
    wb = load_workbook(input_path)  # 不用 read_only=True，以便读取图片
    ws = wb.active

    # 列名映射（第1行为 header）
    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]

    rows = []
    chip_model = None
    last_chip = None    # ffill
    last_module = None  # ffill

    for row in ws.iter_rows(min_row=2, values_only=True):
        raw = dict(zip(headers, row))

        # ffill 芯片型号
        if not _is_empty(raw['芯片型号']):
            last_chip = str(raw['芯片型号']).strip()
            if chip_model is None:
                chip_model = last_chip

        # ffill 模块
        if not _is_empty(raw['模块']):
            last_module = raw['模块']

        # 构建清洗后的行
        cleaned = {
            '芯片型号': last_chip,
            '模块_norm': normalize_module(last_module),
            '引脚功能_clean': clean_string(raw['引脚功能']),
            'IO索引_clean': clean_string(raw['IO索引']),
            '功能备注_clean': clean_string(raw['功能备注']),
            '编号_int': raw['编号'],
            '引脚编号_int': raw['引脚编号'],
            'DMA_bool': to_bool(raw['DMA使用']),
            '波特率_parsed': parse_rate(raw['波特率']),
        }
        rows.append(cleaned)

    # 图片提取（同一个 wb 实例）
    image_infos = _extract_images(ws, images_dir) if images_dir else []

    wb.close()
    return rows, chip_model, image_infos


# ──────────────────────────────────────────────
# 领域化分组与协议聚合
# ──────────────────────────────────────────────

def build_adc_list(group: list[dict]) -> list[ADCConfig]:
    """构建 ADC 引脚列表。"""
    result = []
    for row in group:
        result.append(ADCConfig(
            ID=row['编号_int'],
            Pin_Function=row['引脚功能_clean'],
            IO_Index=row['IO索引_clean'],
            Pin_Number=row['引脚编号_int'],
            DMA_Enabled=row['DMA_bool'] if row['DMA_bool'] else None,
            Role=row['功能备注_clean'],
            images=_build_image_infos(row),
        ))
    return result


def build_hrpwm_list(group: list[dict]) -> list[HRPWMConfig]:
    """构建 HRPWM 引脚列表。"""
    result = []
    for row in group:
        result.append(HRPWMConfig(
            ID=row['编号_int'],
            Pin_Function=row['引脚功能_clean'],
            IO_Index=row['IO索引_clean'],
            Pin_Number=row['引脚编号_int'],
            Frequency_Hz=row['波特率_parsed'],
            Role=row['功能备注_clean'],
            images=_build_image_infos(row),
        ))
    return result


def extract_protocol_instance(pin_func: str, module_norm: str) -> list[tuple[str, str]]:
    """从引脚功能名提取 (协议, 实例) 对。

    处理逗号分隔的多值: 'UART2_TX,UART3_TX' → [('UART', 'UART2'), ('UART', 'UART3')]
    SPI 引脚只有 CS/CLK/MISO/MOSI → 从模块名推断实例
    """
    results = []
    parts = [p.strip() for p in pin_func.split(',')]
    for part in parts:
        # UART: UART2_TX → ('UART', 'UART2')
        m = re.match(r'(UART|CAN)(\d+)', part, re.IGNORECASE)
        if m:
            proto = m.group(1).upper()
            instance = f"{proto}{m.group(2)}"
            results.append((proto, instance))
            continue
        # SPI 引脚: CS/CLK/MISO/MOSI — 从模块名推断
        if part.upper() in ('CS', 'CLK', 'MISO', 'MOSI'):
            # 从 COM_SPI0 提取 SPI0
            spi_match = re.search(r'SPI(\d+)', module_norm, re.IGNORECASE)
            instance = f"SPI{spi_match.group(1)}" if spi_match else 'SPI0'
            results.append(('SPI', instance))
            continue
        # CAN: CAN1_TXD → ('CAN', 'CAN1')
        m = re.match(r'CAN(\d+)', part, re.IGNORECASE)
        if m:
            results.append(('CAN', f"CAN{m.group(1)}"))
            continue
    return results


def build_comm_list(comm_rows: list[dict]) -> list[CommunicationConfig]:
    """构建通讯协议簇列表，聚合多行引脚。"""
    # 按 (协议, 实例) 聚合
    clusters: dict[tuple[str, str], dict] = {}

    for row in comm_rows:
        pin_func = row['引脚功能_clean']
        if not pin_func:
            continue
        module_norm = row['模块_norm']
        pairs = extract_protocol_instance(pin_func, module_norm)

        if not pairs:
            continue

        # 对于每个协议实例对，添加引脚
        # 对于 SPI，一个物理引脚只对应一个实例，直接用第一个
        # 对于 UART，引脚功能含逗号表示同一物理引脚服务多个实例
        # 我们按第一个实例聚合（UART2 为主）
        proto, instance = pairs[0]
        key = (proto, instance)

        if key not in clusters:
            clusters[key] = {
                'protocol': proto,
                'instance': instance,
                'pins': [],
                'baud_rate': row['波特率_parsed'],
                'roles': [],
            }

        # 确定引脚功能名：对于 SPI 用原始名（CS/CLK/MISO/MOSI）
        # 对于 UART/CAN 用原始的第一个功能名
        first_func = pin_func.split(',')[0].strip()
        clusters[key]['pins'].append(CommPin(
            Pin_Function=first_func,
            IO_Index=row['IO索引_clean'],
            Pin_Number=row['引脚编号_int'],
        ))
        if row['功能备注_clean']:
            clusters[key]['roles'].append(row['功能备注_clean'])
        # 更新波特率（取非 None 的值）
        if row['波特率_parsed'] is not None:
            clusters[key]['baud_rate'] = row['波特率_parsed']

    result = []
    for (proto, instance), data in clusters.items():
        role = ', '.join(data['roles']) if data['roles'] else None
        result.append(CommunicationConfig(
            Protocol=data['protocol'],
            Instance=data['instance'],
            Pins=data['pins'],
            Baud_Rate=data['baud_rate'],
            Role=role,
        ))
    return result


def build_gpio_lists(group: list[dict]) -> tuple[list[GPIOConfig], list[GPIOConfig]]:
    """构建 GPIO 引脚列表，按 IO_OUT/IO_IN 子标题分组。

    Returns:
        (gpio_output_list, gpio_input_list)
    """
    gpio_out = []
    gpio_in = []
    current_direction = None

    for row in group:
        pin_func = row['引脚功能_clean']
        if pin_func is not None and not isinstance(pin_func, str):
            pin_func = None

        io_index = row['IO索引_clean']
        pin_number = row['引脚编号_int']
        # normalize empty to None for comparisons
        if io_index is not None and not isinstance(io_index, str):
            io_index = None
        if _is_empty(pin_number):
            pin_number = None

        # 检测子标题行 (IO_OUT / IO_IN)
        # 注意: IO_IN 子标题行本身也携带了数据（PC1, ID1-I）
        if pin_func and pin_func.upper() in ('IO_OUT', 'IO_IN'):
            current_direction = 'OUT' if 'OUT' in pin_func.upper() else 'IN'
            # 如果子标题行本身包含引脚数据，也作为数据行处理
            if io_index is not None or pin_number is not None:
                gpio = GPIOConfig(
                    ID=row['编号_int'],
                    Pin_Function=f"GPIO_{io_index}" if io_index else pin_func,
                    IO_Index=io_index,
                    Pin_Number=pin_number,
                    Direction=current_direction,
                    Role=row['功能备注_clean'],
                    images=_build_image_infos(row),
                )
                if current_direction == 'IN':
                    gpio_in.append(gpio)
                else:
                    gpio_out.append(gpio)
            continue

        # 过滤无效行：IO索引和引脚编号同时为空
        if io_index is None and pin_number is None:
            continue

        gpio = GPIOConfig(
            ID=row['编号_int'],
            Pin_Function=pin_func if pin_func else f"GPIO_{io_index}",
            IO_Index=io_index,
            Pin_Number=pin_number,
            Direction=current_direction,
            Role=row['功能备注_clean'],
            images=_build_image_infos(row),
        )

        if current_direction == 'IN':
            gpio_in.append(gpio)
        else:
            gpio_out.append(gpio)

    return gpio_out, gpio_in


def build_timer_list(group: list[dict]) -> list[TimerCaptureConfig]:
    """构建定时器捕获引脚列表。"""
    result = []
    for row in group:
        result.append(TimerCaptureConfig(
            ID=row['编号_int'],
            Pin_Function=row['引脚功能_clean'],
            IO_Index=row['IO索引_clean'],
            Pin_Number=row['引脚编号_int'],
            Role=row['功能备注_clean'],
            images=_build_image_infos(row),
        ))
    return result


def build_system_list(groups: dict[str, list[dict]]) -> list[SystemConfig]:
    """构建系统引脚列表 (NRST, BOOT, EMU, OSC)。"""
    system_modules = ['NRST', 'BOOT', 'EMU', 'OSC']
    result = []
    for mod in system_modules:
        if mod not in groups:
            continue
        for row in groups[mod]:
            # 跳过无效行（引脚功能为空）
            if _is_empty(row['引脚功能_clean']):
                continue
            result.append(SystemConfig(
                ID=row['编号_int'],
                Pin_Function=row['引脚功能_clean'],
                IO_Index=row['IO索引_clean'],
                Pin_Number=row['引脚编号_int'],
                Category=mod,
                Role=row['功能备注_clean'],
                images=_build_image_infos(row),
            ))
    return result


# ──────────────────────────────────────────────
# 组装与输出
# ──────────────────────────────────────────────

def main(input_path: str, output_path: str, *, extract_images: bool = True) -> None:
    """主函数：读取 → 清洗 → 分组 → 校验 → JSON 输出。"""
    output = Path(output_path)
    images_dir = output.parent / 'images' if extract_images else None

    # 读取与清洗
    rows, chip_model, image_infos = read_and_clean(input_path, images_dir)

    # 关联图片到数据行
    if image_infos:
        _associate_images(rows, image_infos)

    # 按模块分组
    grouped = defaultdict(list)
    for row in rows:
        mod = row['模块_norm']
        if mod:
            grouped[mod].append(row)

    # 领域化分组

    # ADC
    adc_list = build_adc_list(grouped.get('ADC', []))

    # HRPWM
    hrpwm_list = build_hrpwm_list(grouped.get('HRPWM', []))

    # 通讯协议: COM_UART + COM_SPI0 + CAN
    comm_rows = grouped.get('COM_UART', []) + grouped.get('COM_SPI0', []) + grouped.get('CAN', [])
    comm_list = build_comm_list(comm_rows) if comm_rows else []

    # Timer 捕获
    timer_list = build_timer_list(grouped.get('TIMER_CAPTURE', []))

    # GPIO
    gpio_out, gpio_in = build_gpio_lists(grouped.get('GPIO', []))

    # 系统引脚
    system_list = build_system_list(grouped)

    # Pydantic 校验与序列化
    spec = ChipPinSpec(
        Chip_Model=chip_model,
        Subsystems=Subsystems(
            Actuation_HRPWM=hrpwm_list,
            Sensing_ADC=adc_list,
            Communication_and_Storage=comm_list,
            Sensing_Timer=timer_list,
            GPIO_Output=gpio_out,
            GPIO_Input=gpio_in,
            System=system_list,
        ),
    )

    # 输出 JSON
    output.parent.mkdir(parents=True, exist_ok=True)
    json_str = spec.model_dump_json(indent=2, exclude_none=True)
    output.write_text(json_str, encoding='utf-8')

    # 输出统计
    subs = spec.Subsystems
    print(f"Chip Model: {spec.Chip_Model}")
    print(f"ADC: {len(subs.Sensing_ADC)} pins")
    print(f"HRPWM: {len(subs.Actuation_HRPWM)} pins")
    print(f"Communication: {len(subs.Communication_and_Storage)} protocols")
    for c in subs.Communication_and_Storage:
        print(f"  - {c.Protocol} ({c.Instance}): {len(c.Pins)} pins, rate={c.Baud_Rate}")
    print(f"Timer Capture: {len(subs.Sensing_Timer)} pins")
    print(f"GPIO Output: {len(subs.GPIO_Output)} pins")
    print(f"GPIO Input: {len(subs.GPIO_Input)} pins")
    print(f"System: {len(subs.System)} pins")
    if image_infos:
        print(f"Images: {len(image_infos)} extracted to {images_dir}")
    print(f"\nOutput written to: {output_path}")


def cli():
    """命令行入口。"""
    import argparse

    parser = argparse.ArgumentParser(
        prog='tae-pinmap-parser',
        description='解析硬件引脚需求 Excel 文件，输出结构化 JSON',
    )
    parser.add_argument('input', help='输入 Excel 文件路径 (.xlsx)')
    parser.add_argument('outdir', nargs='?', default='.',
                        help='输出目录 (默认: 当前目录)')
    parser.add_argument('-o', '--output', default=None,
                        help='输出文件名 (默认: 与输入同名的 .json)')
    parser.add_argument('--no-images', action='store_true',
                        help='不提取嵌入图片')
    args = parser.parse_args()

    if args.output:
        out_file = Path(args.outdir) / args.output
    else:
        out_file = Path(args.outdir) / (Path(args.input).stem + '.json')

    main(str(args.input), str(out_file), extract_images=not args.no_images)


if __name__ == '__main__':
    cli()
