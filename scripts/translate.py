#!/usr/bin/env python3
"""
Academic Translator v2.0 — MinerU + DeepSeek v4-pro 学术论文翻译系统
结合 MinerU 精确解析和 DeepSeek 高质量翻译，保留公式/表格/图片排版
术语库自动积累 | 纯中文输出 | 缓存复用
"""

import json
import os
import re
import sys
import time
import hashlib
import subprocess
from pathlib import Path
from typing import Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

# ============================================================
# 配置
# ============================================================

SKILL_DIR = Path(__file__).parent.parent
TERMINOLOGY_PATH = SKILL_DIR / "references" / "terminology.json"
CACHE_DIR = SKILL_DIR / "cache"

# DeepSeek v4-pro 配置
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-v4-pro"

# 默认输出目录（Windows 可访问）
DEFAULT_OUTPUT = Path("/mnt/e/Hermes Folder/output/academic-translator")

# ============================================================
# API Key
# ============================================================

def get_api_key() -> str:
    """从环境变量 → Hermes 配置 → API.txt 三级查找 API key"""
    key = os.environ.get("DEEPSEEK_API_KEY", "")
    if key:
        return key

    # 从 Hermes config.yaml
    config_path = Path.home() / ".hermes" / "config.yaml"
    if config_path.exists():
        try:
            import yaml
            with open(config_path) as f:
                config = yaml.safe_load(f)
            providers = config.get("providers", {})
            for name, prov in providers.items():
                if "deepseek" in name.lower():
                    key = prov.get("api_key", "")
                    if key:
                        return key
        except Exception:
            pass

    # 从 API.txt
    api_txt = Path(os.path.expanduser("~/Desktop/API.txt"))
    if api_txt.exists():
        for line in api_txt.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "deepseek" in line.lower() and "sk-" in line:
                m = re.search(r'sk-[a-zA-Z0-9]+', line)
                if m:
                    return m.group()

    return ""


# ============================================================
# 术语库
# ============================================================

def load_terminology() -> dict:
    """加载术语库，扁平化为 {en: zh} 字典"""
    if TERMINOLOGY_PATH.exists():
        with open(TERMINOLOGY_PATH) as f:
            data = json.load(f)
        data.pop("_meta", None)
        flat = {}
        for category in data.values():
            if isinstance(category, dict):
                flat.update(category)
        return flat
    return {}


def load_terminology_by_category() -> dict:
    """加载术语库，保留分类结构"""
    if TERMINOLOGY_PATH.exists():
        with open(TERMINOLOGY_PATH) as f:
            data = json.load(f)
        data.pop("_meta", None)
        return data
    return {}


def update_terminology(new_terms: dict) -> int:
    """将新术语自动合并到术语库，返回新增数量"""
    if not new_terms:
        return 0

    data = load_terminology_by_category()
    if not data:
        data = {"auto_learned": {}}

    # 确保有 auto_learned 分类
    if "auto_learned" not in data:
        data["auto_learned"] = {}

    existing = {}
    for cat in data.values():
        if isinstance(cat, dict):
            existing.update(cat)

    added = 0
    for en, zh in new_terms.items():
        if en not in existing and zh and len(en) > 2:
            data["auto_learned"][en] = zh
            added += 1

    if added > 0:
        # 加回 _meta
        data["_meta"] = {
            "version": "2.0.0",
            "created": "2026-05-02",
            "description": "地质学/古地磁学/旋回地层学中英文术语库",
            "update_policy": "翻译后自动积累 + 人工审核",
            "last_updated": time.strftime("%Y-%m-%d %H:%M")
        }
        TERMINOLOGY_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(TERMINOLOGY_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"  📚 术语库已更新：+{added} 新术语（auto_learned 分类）")
        print(f"  📁 位置: {TERMINOLOGY_PATH}")

    return added


def build_terminology_prompt(terms: dict) -> str:
    """构建术语注入 prompt"""
    if not terms:
        return ""
    lines = ["已知专业术语对照（翻译时必须使用以下译法）："]
    for en, zh in sorted(terms.items()):
        lines.append(f"  {en} → {zh}")
    return "\n".join(lines)


# ============================================================
# Markdown 分段器
# ============================================================

class MarkdownSegmenter:
    """将 MinerU 输出的 Markdown 分段为可翻译/不可翻译的块"""

    SKIP_PATTERNS = [
        r'^\$\$',                    # 公式块
        r'^\!\[',                    # 图片引用
        r'^DOI:',                    # DOI
        r'^\d+\s+\d{4}',            # 中图分类号
        r'^文章编号:',               # 文章编号
        r'^中图分类号:',             # 分类号
        r'^文献标志码:',             # 标志码
        r'^收稿日期:',               # 收稿日期
        r'^基金项目:',               # 基金
    ]

    HEADER_PATTERN = re.compile(r'^(#{1,6})\s+(.+)$')

    def segment(self, markdown: str) -> list:
        """将 Markdown 分段为 (type, content, needs_translation) 的列表"""
        segments = []
        lines = markdown.split('\n')
        i = 0
        in_equation = False
        equation_buffer = []

        while i < len(lines):
            line = lines[i]

            # 公式块处理
            if line.strip().startswith('$$'):
                if in_equation:
                    equation_buffer.append(line)
                    segments.append(('equation', '\n'.join(equation_buffer), False))
                    equation_buffer = []
                    in_equation = False
                else:
                    equation_buffer = [line]
                    in_equation = True
                i += 1
                continue

            if in_equation:
                equation_buffer.append(line)
                i += 1
                continue

            # 跳过不需要翻译的内容
            if any(re.match(p, line.strip()) for p in self.SKIP_PATTERNS):
                segments.append(('skip', line, False))
                i += 1
                continue

            # 空行
            if not line.strip():
                segments.append(('blank', '', False))
                i += 1
                continue

            # 标题
            m = self.HEADER_PATTERN.match(line)
            if m:
                segments.append(('header', line, True))
                i += 1
                continue

            # 图表标题
            if re.match(r'^(图\s*\d|表\s*\d|Fig\.|Table|Figure)', line.strip(), re.IGNORECASE):
                segments.append(('caption', line, True))
                i += 1
                continue

            # 参考文献标题
            if re.match(r'^##?\s*(参考文献|References|引用)', line.strip()):
                segments.append(('ref_header', line, True))
                i += 1
                continue

            # 参考文献条目
            if re.match(r'^\[\d+\]', line.strip()):
                segments.append(('ref_entry', line, False))
                i += 1
                continue

            # 普通正文段落 - 合并连续行
            para_lines = [line]
            i += 1
            while i < len(lines):
                next_line = lines[i]
                if (not next_line.strip() or
                    self.HEADER_PATTERN.match(next_line) or
                    next_line.strip().startswith('$$') or
                    re.match(r'^\!\[', next_line.strip()) or
                    re.match(r'^(图\s*\d|表\s*\d|Fig\.|Table|Figure)', next_line.strip(), re.IGNORECASE) or
                    re.match(r'^\[\d+\]', next_line.strip())):
                    break
                para_lines.append(next_line)
                i += 1

            para_text = '\n'.join(para_lines).strip()
            if para_text:
                segments.append(('paragraph', para_text, True))

        return segments


# ============================================================
# DeepSeek 翻译器
# ============================================================

class DeepSeekTranslator:
    """DeepSeek v4-pro 翻译器"""

    def __init__(self, api_key: str, terminology: dict):
        self.api_key = api_key
        self.terminology = terminology
        self.terminology_prompt = build_terminology_prompt(terminology)
        self.cache = self._load_cache()

    def _load_cache(self) -> dict:
        cache_file = CACHE_DIR / "translation_cache.json"
        if cache_file.exists():
            try:
                with open(cache_file) as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {}
        return {}

    def _save_cache(self):
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cache_file = CACHE_DIR / "translation_cache.json"
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, ensure_ascii=False, indent=2)

    def _cache_key(self, text: str) -> str:
        return hashlib.md5(text.encode()).hexdigest()

    def _build_system_prompt(self) -> str:
        return f"""你是地球科学专业翻译引擎，专精古地磁学、旋回地层学、沉积学领域。

翻译规则：
1. 地层名称保留英文原文 + 中文后缀（如 Browne Formation → Browne 组）
2. 地名保留英文 + 后缀（如 Officer Basin → Officer 盆地）
3. 专业术语首次出现时用「中文(英文)」格式，之后直接用中文
4. 单位保留原文：ka, Ma, Ga, m, km, °C, wt%
5. 保留所有 LaTeX 公式标记（$$...$$）不变
6. 保留图片引用标记 ![](images/...) 不变
7. 保留 Markdown 格式标记（# ## ** * []()等）
8. 保留括号中的数字引用 [1-4] [25] 等不变
9. 参考文献不翻译，保持原文
10. 只输出翻译结果，不要解释

{self.terminology_prompt}"""

    def translate_segment(self, text: str, segment_type: str = 'paragraph') -> str:
        """翻译单个文本段"""
        if not text.strip():
            return text

        ck = self._cache_key(text)
        if ck in self.cache:
            return self.cache[ck]

        try:
            from openai import OpenAI
            client = OpenAI(base_url=DEEPSEEK_BASE_URL, api_key=self.api_key)

            if segment_type == 'header':
                user_prompt = f"翻译以下标题为中文，保持 Markdown 格式：\n\n{text}"
            elif segment_type == 'caption':
                user_prompt = f"翻译以下图表标题为中文，保留编号和引用：\n\n{text}"
            else:
                user_prompt = f"翻译以下学术文本为中文：\n\n{text}"

            response = client.chat.completions.create(
                model=DEEPSEEK_MODEL,
                messages=[
                    {"role": "system", "content": self._build_system_prompt()},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1,
                max_tokens=4096
            )

            result = response.choices[0].message.content.strip()
            self.cache[ck] = result
            self._save_cache()
            return result

        except Exception as e:
            print(f"  ⚠️ 翻译失败: {e}", file=sys.stderr)
            return f"[翻译失败: {text[:50]}...]"

    def translate_batch(self, segments: list, delay: float = 0.3,
                        concurrency: int = 1) -> list:
        """批量翻译，带缓存复用和速率控制"""
        results = []
        translatable = [(i, seg) for i, seg in enumerate(segments)
                        if seg[2] and seg[1].strip()]
        cached = sum(1 for _, (t, c, n) in translatable
                     if self._cache_key(c) in self.cache)
        to_translate = len(translatable) - cached

        if cached > 0:
            print(f"  💾 缓存命中 {cached}/{len(translatable)} 段，需翻译 {to_translate} 段")

        done = 0
        for seg_type, content, needs_translation in segments:
            if needs_translation and content.strip():
                done += 1
                ck = self._cache_key(content)
                is_cached = ck in self.cache
                label = "💾" if is_cached else "🔄"
                print(f"  {label} [{done}/{len(translatable)}] {seg_type}: {content[:40]}...")
                translated = self.translate_segment(content, seg_type)
                results.append((seg_type, content, translated))
                if not is_cached and delay > 0:
                    time.sleep(delay)
            else:
                results.append((seg_type, content, content))

        return results


# ============================================================
# 输出组装器
# ============================================================

class OutputAssembler:
    """组装纯中文翻译输出"""

    @staticmethod
    def build_translated(segments: list) -> str:
        """构建纯中文版（公式/图片/参考文献保留原文）"""
        lines = []
        for seg_type, original, translated in segments:
            if seg_type == 'blank':
                lines.append('')
            elif seg_type in ('equation', 'skip'):
                lines.append(original)
            elif seg_type == 'header':
                m = re.match(r'^(#{1,6})\s+(.+)$', translated)
                if m:
                    lines.append(f"{m.group(1)} {m.group(2)}")
                else:
                    lines.append(translated)
                lines.append('')
            elif seg_type == 'ref_entry':
                lines.append(original)
            elif seg_type == 'ref_header':
                lines.append(translated)
                lines.append('')
            else:
                lines.append(translated)
                lines.append('')

        return '\n'.join(lines)


# ============================================================
# 术语提取器
# ============================================================

class TerminologyExtractor:
    """从翻译结果中自动提取新术语"""

    TERM_PATTERNS = [
        # 地层名 Formation/Group/Member/Basin
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+(?:Formation|Group|Basin|Member))',
        # 方法/技术名
        r'([A-Z][a-z]+(?:\s+[a-z]+){0,2}\s+(?:method|technique|analysis|index|ratio|test))',
        # 带缩写的术语
        r'([A-Z][a-z]+(?:\s+[a-z]+){0,3}\s*\([A-Z]{2,6}\))',
        # 大写开头的四词及以内专有名词（排除常见词）
        r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})',
    ]

    # 排除常见词
    EXCLUDE = {
        'The', 'This', 'That', 'These', 'Those', 'However', 'Therefore',
        'Furthermore', 'Moreover', 'Although', 'Nevertheless', 'In addition',
        'For example', 'Figure', 'Table', 'Study', 'Results', 'Conclusion',
        'Abstract', 'Introduction', 'Discussion', 'References',
    }

    @staticmethod
    def extract_new_terms(original: str, translated: str, existing: dict) -> dict:
        """从原文和译文中提取新术语"""
        new_terms = {}

        for pattern in TerminologyExtractor.TERM_PATTERNS:
            for m in re.finditer(pattern, original):
                en_term = m.group(1).strip()
                if en_term in existing or en_term in TerminologyExtractor.EXCLUDE:
                    continue
                if len(en_term) < 4:
                    continue

                # 查找译文中的对应中文（中英文括号模式）
                escaped = re.escape(en_term)
                zh_match = re.search(
                    rf'([\u4e00-\u9fff][\u4e00-\u9fff\s()（）]*?)\s*[\(（]{escaped}[\)）]',
                    translated
                )
                if zh_match:
                    new_terms[en_term] = zh_match.group(1).strip()

        return new_terms


# ============================================================
# 主翻译流程
# ============================================================

class AcademicTranslator:
    """学术论文翻译主流程"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or get_api_key()
        if not self.api_key:
            raise ValueError(
                "未找到 DeepSeek API key。\n"
                "请设置: export DEEPSEEK_API_KEY=sk-xxx\n"
                "或检查: ~/Desktop/API.txt"
            )

        self.terminology = load_terminology()
        self.segmenter = MarkdownSegmenter()
        self.translator = DeepSeekTranslator(self.api_key, self.terminology)
        self.assembler = OutputAssembler()

    def translate_file(self, input_path: str, output_dir: str = None) -> dict:
        """翻译单个 Markdown 文件，输出纯中文版"""
        input_path = Path(input_path)
        if not input_path.exists():
            raise FileNotFoundError(f"输入文件不存在: {input_path}")

        if output_dir is None:
            output_dir = DEFAULT_OUTPUT
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        stem = input_path.stem
        print(f"\n📄 翻译文件: {input_path.name}")
        print(f"📁 输出目录: {output_dir}")

        # 1. 读取
        markdown = input_path.read_text(encoding='utf-8')
        print(f"📝 总字符数: {len(markdown)}")

        # 2. 分段
        segments = self.segmenter.segment(markdown)
        translatable = sum(1 for _, _, t in segments if t)
        print(f"📊 总段落: {len(segments)}，需翻译: {translatable}")

        # 3. 翻译
        print(f"\n🔄 开始翻译（DeepSeek {DEEPSEEK_MODEL}）...")
        start_time = time.time()
        translated_segments = self.translator.translate_batch(segments)
        elapsed = time.time() - start_time
        print(f"✅ 翻译完成，耗时 {elapsed:.1f} 秒")

        # 4. 组装输出（纯中文版）
        translated_md = self.assembler.build_translated(translated_segments)
        output_path = output_dir / f"{stem}-中文翻译.md"
        output_path.write_text(translated_md, encoding='utf-8')
        print(f"\n📄 翻译文件: {output_path}")

        # 5. 自动提取并合并新术语
        new_terms = {}
        for seg_type, original, translated in translated_segments:
            if seg_type == 'paragraph':
                found = TerminologyExtractor.extract_new_terms(
                    original, translated, self.terminology
                )
                new_terms.update(found)

        added = update_terminology(new_terms)

        return {
            "input": str(input_path),
            "output": str(output_path),
            "elapsed": elapsed,
            "segments": len(segments),
            "translated": translatable,
            "new_terms_added": added,
        }

    def translate_pdf(self, pdf_path: str, output_dir: str = None) -> dict:
        """端到端：PDF → MinerU 解析 → 翻译"""
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF 文件不存在: {pdf_path}")

        stem = pdf_path.stem

        # 1. MinerU 解析
        mineru_output = Path("/mnt/e/Hermes Folder/temp/mineru_translate") / stem
        mineru_output.mkdir(parents=True, exist_ok=True)

        print(f"🔧 MinerU 解析: {pdf_path.name}...")
        result = subprocess.run(
            ["mineru", "-p", str(pdf_path), "-o", str(mineru_output), "-b", "pipeline"],
            capture_output=True, text=True, timeout=600,
            env={**os.environ, "MINERU_MODEL_SOURCE": "local"}
        )
        if result.returncode != 0:
            print(f"⚠️ MinerU 警告: {result.stderr[-300:]}")

        # 2. 找到 Markdown
        md_files = list(mineru_output.rglob("*.md"))
        if not md_files:
            raise FileNotFoundError(f"MinerU 未生成 Markdown: {mineru_output}")

        md_path = md_files[0]
        print(f"📝 解析结果: {md_path} ({md_path.stat().st_size / 1024:.1f} KB)")

        # 3. 翻译
        return self.translate_file(str(md_path), output_dir)

    def translate_zotero(self, zotero_key: str, output_dir: str = None) -> dict:
        """端到端：Zotero → PDF → MinerU → 翻译"""
        # storage_dir = Path(f"/mnt/c/Users/YOUR_USERNAME/Zotero/storage/{zotero_key}")  # 请修改为自己的路径
    storage_dir = None
        if not storage_dir.exists():
            raise FileNotFoundError(f"Zotero 存储目录不存在: {storage_dir}")

        pdf_files = list(storage_dir.glob("*.pdf"))
        if not pdf_files:
            raise FileNotFoundError(f"未找到 PDF 文件: {storage_dir}")

        pdf_path = pdf_files[0]
        print(f"📚 找到 PDF: {pdf_path.name}")

        if output_dir is None:
            output_dir = DEFAULT_OUTPUT / zotero_key

        return self.translate_pdf(str(pdf_path), output_dir)


# ============================================================
# CLI
# ============================================================

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Academic Translator v2.0 — MinerU + DeepSeek v4-pro 学术论文翻译"
    )
    parser.add_argument("input", help="PDF/Markdown 文件路径，或 Zotero key（配合 --zotero）")
    parser.add_argument("-o", "--output", help="输出目录（默认 E:\\Hermes Folder\\output\\academic-translator）")
    parser.add_argument("--pdf", action="store_true", help="输入为 PDF，先 MinerU 解析再翻译")
    parser.add_argument("--zotero", action="store_true", help="输入为 Zotero key，端到端翻译")
    parser.add_argument("--api-key", help="DeepSeek API key（默认自动查找）")
    parser.add_argument("--delay", type=float, default=0.3, help="API 调用间隔秒数（默认 0.3）")
    parser.add_argument("--model", default=DEEPSEEK_MODEL, help=f"DeepSeek 模型名（默认 {DEEPSEEK_MODEL}）")

    args = parser.parse_args()

    global DEEPSEEK_MODEL
    DEEPSEEK_MODEL = args.model

    translator = AcademicTranslator(api_key=args.api_key)

    if args.zotero:
        result = translator.translate_zotero(args.input, args.output)
    elif args.pdf:
        result = translator.translate_pdf(args.input, args.output)
    else:
        result = translator.translate_file(args.input, args.output)

    print(f"\n{'='*50}")
    print(f"✅ 翻译完成!")
    print(f"  📊 段落: {result['segments']}（翻译 {result['translated']}）")
    print(f"  ⏱️ 耗时: {result['elapsed']:.1f} 秒")
    print(f"  📚 新术语: +{result['new_terms_added']} 个")
    print(f"  📄 输出: {result['output']}")


if __name__ == "__main__":
    main()
