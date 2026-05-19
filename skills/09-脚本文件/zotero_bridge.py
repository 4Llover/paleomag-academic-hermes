"""
Hermes ↔ Zotero Bridge v2.0
三层架构：SQLite(本地读,极速) + Web API(写操作,pyzotero) + Local API(健康检查)

写操作需要 Zotero Web API key → https://www.zotero.org/settings/keys

用法:
  from bridge import ZoteroBridge
  z = ZoteroBridge()
  
  # 读（无需 API key，直接查 SQLite）
  papers = z.search("古地磁 华南")
  paper  = z.get_paper("ABC123")
  
  # 写（需要 API key，通过 Web API 自动同步）
  key = z.add_paper({"title": "...", "creators": [...], "date": "2024"})
  z.add_note(key, "这篇论文的核心发现是...")
  z.add_tag(key, "古地磁学")
  z.add_to_collection(key, "华南新元古")
"""

import sqlite3
import json
import os
import re
import yaml
import uuid
from pathlib import Path
from datetime import datetime


# ═══════════════════════════════════════════
# Zotero 字段常量
# ═══════════════════════════════════════════

ITEM_TYPE_JOURNAL_ARTICLE = "journalArticle"
ITEM_TYPE_NOTE = "note"
ITEM_TYPE_ATTACHMENT = "attachment"

# Zotero itemTypeID → name 映射
TYPE_ID_MAP = {
    1: "annotation", 2: "artwork", 3: "attachment", 4: "audioRecording",
    5: "bill", 6: "blogPost", 7: "book", 8: "bookSection",
    9: "case", 10: "computerProgram", 11: "conferencePaper", 12: "dictionaryEntry",
    13: "document", 14: "email", 15: "encyclopediaArticle", 16: "film",
    17: "forumPost", 18: "hearing", 19: "instantMessage", 20: "interview",
    21: "journalArticle", 22: "letter", 23: "magazineArticle", 24: "manuscript",
    25: "map", 26: "newspaperArticle", 27: "note", 28: "patent",
    29: "podcast", 30: "presentation", 31: "radioBroadcast", 32: "report",
    33: "statute", 34: "tvBroadcast", 35: "thesis", 36: "videoRecording",
    37: "webpage", 38: "preprint",
}


# ═══════════════════════════════════════════
# 配置加载
# ═══════════════════════════════════════════

def _load_config():
    """从 Hermes config 读取 Zotero 配置"""
    config_paths = [
        os.path.expanduser("~/.hermes/config.yaml"),
        os.path.expanduser("~/.hermes/config.yml"),
    ]
    for cp in config_paths:
        if os.path.exists(cp):
            with open(cp) as f:
                config = yaml.safe_load(f) or {}
            zotero_cfg = config.get("zotero", {})
            if zotero_cfg:
                return {
                    "api_key": zotero_cfg.get("api_key", ""),
                    "user_id": str(zotero_cfg.get("user_id", "")),
                    "library_type": zotero_cfg.get("library_type", "user"),
                    "db_path": zotero_cfg.get("db_path", "/mnt/c/Users/YOUR_WINDOWS_USER/Zotero/zotero.sqlite"),
                    "storage_path": zotero_cfg.get("storage_path", "/mnt/c/Users/YOUR_WINDOWS_USER/Zotero/storage"),
                }
    return {}


_CONFIG = None


def get_config():
    global _CONFIG
    if _CONFIG is None:
        _CONFIG = _load_config()
    return _CONFIG


# ═══════════════════════════════════════════
# SQLiteReader — 所有读操作（无需 API key）
# ═══════════════════════════════════════════

class SQLiteReader:
    """直接读 Zotero SQLite 数据库的只读层"""

    def __init__(self, db_path=None, storage_path=None):
        cfg = get_config()
        self.db_path = db_path or cfg.get("db_path", "/mnt/c/Users/YOUR_WINDOWS_USER/Zotero/zotero.sqlite")
        self.storage_path = storage_path or cfg.get("storage_path", "/mnt/c/Users/YOUR_WINDOWS_USER/Zotero/storage")
        self._conn = None

    @property
    def conn(self):
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
        return self._conn

    # ── 统计 ──

    def stats(self):
        c = self.conn
        return {
            "total_items": c.execute("SELECT COUNT(*) FROM items WHERE itemTypeID NOT IN (1,14)").fetchone()[0],
            "journals": c.execute("SELECT COUNT(*) FROM items WHERE itemTypeID=22").fetchone()[0],
            "theses": c.execute("SELECT COUNT(*) FROM items WHERE itemTypeID=37").fetchone()[0],
            "books": c.execute("SELECT COUNT(*) FROM items WHERE itemTypeID=7").fetchone()[0],
            "PDFs": c.execute("SELECT COUNT(*) FROM itemAttachments WHERE contentType='application/pdf'").fetchone()[0],
            "notes": c.execute("SELECT COUNT(*) FROM itemNotes").fetchone()[0],
            "collections": c.execute("SELECT COUNT(*) FROM collections").fetchone()[0],
            "tags": c.execute("SELECT COUNT(*) FROM tags").fetchone()[0],
        }

    def collections(self):
        rows = self.conn.execute("""
            SELECT c.collectionName, COUNT(ci.itemID) as cnt
            FROM collections c
            LEFT JOIN collectionItems ci ON c.collectionID = ci.collectionID
            GROUP BY c.collectionID ORDER BY cnt DESC
        """).fetchall()
        return [{"name": r[0], "count": r[1]} for r in rows]

    def recent(self, limit=10):
        rows = self.conn.execute("""
            SELECT i.itemID, i.key, i.dateAdded,
                (SELECT idv.value FROM itemData id
                 JOIN itemDataValues idv ON id.valueID=idv.valueID
                 WHERE id.itemID=i.itemID AND id.fieldID=1) as title,
                (SELECT GROUP_CONCAT(cr.lastName, '; ')
                 FROM itemCreators ic JOIN creators cr ON ic.creatorID=cr.creatorID
                 WHERE ic.itemID=i.itemID) as authors,
                it.typeName
            FROM items i
            JOIN itemTypes it ON i.itemTypeID = it.itemTypeID
            WHERE i.itemTypeID NOT IN (1,3,28)
            ORDER BY i.dateAdded DESC LIMIT ?
        """, (limit,)).fetchall()
        return [dict(r) for r in rows]

    def top_tags(self, limit=20):
        rows = self.conn.execute("""
            SELECT t.name, COUNT(it.itemID) as cnt
            FROM tags t
            JOIN itemTags it ON t.tagID = it.tagID
            GROUP BY t.tagID ORDER BY cnt DESC LIMIT ?
        """, (limit,)).fetchall()
        return [{"name": r[0], "count": r[1]} for r in rows]

    # ── 搜索 ──

    def search(self, keyword, limit=20, search_in="all"):
        c = self.conn
        keywords = keyword.strip().split()
        if not keywords:
            keywords = [keyword]

        if search_in == "tag":
            rows = c.execute("""
                SELECT DISTINCT i.itemID, i.key, i.dateAdded,
                    (SELECT idv.value FROM itemData id
                     JOIN itemDataValues idv ON id.valueID=idv.valueID
                     WHERE id.itemID=i.itemID AND id.fieldID=1) as title,
                    (SELECT idv.value FROM itemData id
                     JOIN itemDataValues idv ON id.valueID=idv.valueID
                     WHERE id.itemID=i.itemID AND id.fieldID=2) as abstract,
                    (SELECT GROUP_CONCAT(c2.lastName||' '||c2.firstName, '; ')
                     FROM itemCreators ic2
                     JOIN creators c2 ON ic2.creatorID=c2.creatorID
                     WHERE ic2.itemID=i.itemID) as authors,
                    (SELECT GROUP_CONCAT(t2.name, ', ')
                     FROM itemTags it2 JOIN tags t2 ON it2.tagID=t2.tagID
                     WHERE it2.itemID=i.itemID) as tags,
                    it.typeName
                FROM items i
                JOIN itemTypes it ON i.itemTypeID = it.itemTypeID
                JOIN itemTags itg ON i.itemID = itg.itemID
                JOIN tags t ON itg.tagID = t.tagID
                WHERE t.name LIKE ? AND i.itemTypeID NOT IN (1,3,28)
                ORDER BY i.dateAdded DESC LIMIT ?
            """, (f"%{keyword}%", limit)).fetchall()
        else:
            where_clauses = []
            params = []
            for kw in keywords:
                like_kw = f"%{kw}%"
                where_clauses.append(
                    "(idv_title.value LIKE ? OR idv_abs.value LIKE ? OR cr.lastName LIKE ? OR cr.firstName LIKE ?)"
                )
                params.extend([like_kw, like_kw, like_kw, like_kw])
            where_sql = " AND ".join(where_clauses)
            params.append(limit)

            sql = f"""
                SELECT DISTINCT i.itemID, i.key, i.dateAdded,
                    (SELECT idv.value FROM itemData id
                     JOIN itemDataValues idv ON id.valueID=idv.valueID
                     WHERE id.itemID=i.itemID AND id.fieldID=1) as title,
                    (SELECT idv.value FROM itemData id
                     JOIN itemDataValues idv ON id.valueID=idv.valueID
                     WHERE id.itemID=i.itemID AND id.fieldID=2) as abstract,
                    (SELECT GROUP_CONCAT(c2.lastName||' '||c2.firstName, '; ')
                     FROM itemCreators ic2
                     JOIN creators c2 ON ic2.creatorID=c2.creatorID
                     WHERE ic2.itemID=i.itemID) as authors,
                    (SELECT GROUP_CONCAT(t2.name, ', ')
                     FROM itemTags it2 JOIN tags t2 ON it2.tagID=t2.tagID
                     WHERE it2.itemID=i.itemID) as tags,
                    it.typeName
                FROM items i
                JOIN itemTypes it ON i.itemTypeID = it.itemTypeID
                LEFT JOIN itemData id_title ON i.itemID=id_title.itemID AND id_title.fieldID=1
                LEFT JOIN itemDataValues idv_title ON id_title.valueID=idv_title.valueID
                LEFT JOIN itemData id_abs ON i.itemID=id_abs.itemID AND id_abs.fieldID=2
                LEFT JOIN itemDataValues idv_abs ON id_abs.valueID=idv_abs.valueID
                LEFT JOIN itemCreators ic ON i.itemID=ic.itemID
                LEFT JOIN creators cr ON ic.creatorID=cr.creatorID
                WHERE i.itemTypeID NOT IN (1,3,28)
                  AND ({where_sql})
                ORDER BY i.dateAdded DESC LIMIT ?
            """
            rows = c.execute(sql, params).fetchall()

        return [dict(r) for r in rows]

    def by_collection(self, collection_name, limit=50):
        rows = self.conn.execute("""
            SELECT i.itemID, i.key, i.dateAdded,
                (SELECT idv.value FROM itemData id
                 JOIN itemDataValues idv ON id.valueID=idv.valueID
                 WHERE id.itemID=i.itemID AND id.fieldID=1) as title,
                (SELECT GROUP_CONCAT(cr.lastName||' '||cr.firstName, '; ')
                 FROM itemCreators ic JOIN creators cr ON ic.creatorID=cr.creatorID
                 WHERE ic.itemID=i.itemID) as authors,
                (SELECT GROUP_CONCAT(t.name, ', ')
                 FROM itemTags it JOIN tags t ON it.tagID=t.tagID
                 WHERE it.itemID=i.itemID) as tags,
                it.typeName
            FROM items i
            JOIN itemTypes it ON i.itemTypeID = it.itemTypeID
            JOIN collectionItems ci ON i.itemID = ci.itemID
            JOIN collections c ON ci.collectionID = c.collectionID
            WHERE c.collectionName = ? AND i.itemTypeID NOT IN (1,3,28)
            ORDER BY i.dateAdded DESC LIMIT ?
        """, (collection_name, limit)).fetchall()
        return [dict(r) for r in rows]

    # ── 详情 ──

    def get_paper(self, item_key):
        c = self.conn
        item = c.execute("""
            SELECT i.itemID, i.key, it.typeName, i.dateAdded, i.dateModified
            FROM items i
            JOIN itemTypes it ON i.itemTypeID = it.itemTypeID
            WHERE i.key = ?
        """, (item_key,)).fetchone()
        if not item:
            return None

        result = dict(item)
        fields = {
            1: "title", 2: "abstract", 3: "publicationTitle",
            4: "volume", 5: "issue", 6: "pages",
            7: "date", 8: "DOI", 9: "ISSN", 10: "URL",
            13: "publisher", 14: "place", 27: "language"
        }
        for fid, fname in fields.items():
            val = c.execute("""
                SELECT idv.value FROM itemData id
                JOIN itemDataValues idv ON id.valueID=idv.valueID
                WHERE id.itemID=? AND id.fieldID=?
            """, (result["itemID"], fid)).fetchone()
            if val:
                result[fname] = val[0]

        authors = c.execute("""
            SELECT cr.firstName, cr.lastName, ct.creatorType as role
            FROM itemCreators ic
            JOIN creators cr ON ic.creatorID = cr.creatorID
            LEFT JOIN creatorTypes ct ON ic.creatorTypeID = ct.creatorTypeID
            WHERE ic.itemID = ? ORDER BY ic.orderIndex
        """, (result["itemID"],)).fetchall()
        result["authors"] = [{"first": a[0] or "", "last": a[1] or "", "role": a[2]} for a in authors]

        atts = c.execute("""
            SELECT path, contentType FROM itemAttachments
            WHERE parentItemID = ? AND contentType = 'application/pdf'
        """, (result["itemID"],)).fetchall()
        result["pdfs"] = []
        for a in atts:
            path = a[0]
            if path and path.startswith("storage:"):
                path = path.replace("storage:", "")
                full_path = os.path.join(self.storage_path, path)
                if os.path.exists(full_path):
                    result["pdfs"].append(full_path)
            elif path and os.path.exists(path):
                result["pdfs"].append(path)

        tags = c.execute("""
            SELECT t.name FROM itemTags it
            JOIN tags t ON it.tagID = t.tagID
            WHERE it.itemID = ?
        """, (result["itemID"],)).fetchall()
        result["tags"] = [t[0] for t in tags]

        return result

    def get_notes(self, item_key):
        c = self.conn
        item = c.execute("SELECT itemID FROM items WHERE key=?", (item_key,)).fetchone()
        if not item:
            return []

        notes = c.execute("""
            SELECT inote.itemID, inote.note, inote.title
            FROM itemNotes inote
            WHERE inote.parentItemID = ?
            ORDER BY inote.itemID
        """, (item["itemID"],)).fetchall()

        result = []
        for n in notes:
            note_text = n["note"] or ""
            clean = re.sub(r'<[^>]+>', '', note_text)
            clean = re.sub(r'\s+', ' ', clean).strip()
            result.append({
                "note_id": n["itemID"],
                "title": n["title"] or "",
                "text_clean": clean[:500] + ("..." if len(clean) > 500 else "")
            })
        return result

    def has_api_key_configured(self):
        cfg = get_config()
        return bool(cfg.get("api_key") and cfg.get("user_id"))

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None


# ═══════════════════════════════════════════
# ZoteroWriter — 写操作（需要 Web API key）
# ═══════════════════════════════════════════

class ZoteroWriter:
    """通过 Zotero Web API (pyzotero) 进行写操作。
    所有写入会自动同步到 Zotero 客户端。
    """

    def __init__(self):
        cfg = get_config()
        self.api_key = cfg.get("api_key", "")
        self.user_id = cfg.get("user_id", "")
        self.library_type = cfg.get("library_type", "user")

        if not self.api_key or not self.user_id:
            self._zot = None
        else:
            from pyzotero import zotero as zt
            self._zot = zt.Zotero(self.user_id, self.library_type, self.api_key)

    @property
    def zot(self):
        if self._zot is None:
            raise RuntimeError(
                "Zotero Web API 未配置。请先设置 API key:\n"
                "1. 访问 https://www.zotero.org/settings/keys\n"
                "2. 创建新 key，勾选 'Allow library access' + 'Allow notes access'\n"
                "3. 运行: hermes config set zotero.api_key '你的key'\n"
                "4. 运行: hermes config set zotero.user_id '你的userID'\n"
                "    （userID 在 https://www.zotero.org/settings/keys 页面顶部）"
            )
        return self._zot

    def is_configured(self):
        return bool(self._zot)

    # ── 新建文献 ──

    def add_paper(self, metadata):
        """
        添加一篇论文到 Zotero 库。
        
        metadata 字典支持:
        - title (str, 必填): 标题
        - creators (list, 可选): 作者列表，每项 {"firstName": "名", "lastName": "姓", "creatorType": "author"}
        - abstractNote (str, 可选): 摘要
        - date (str, 可选): 出版日期，如 "2024" 或 "2024-03"
        - publicationTitle (str, 可选): 期刊名
        - volume, issue, pages (str, 可选)
        - DOI, ISSN, URL (str, 可选)
        - extra (str, 可选): 额外信息
        - tags (list, 可选): 标签列表 [{"tag": "古地磁学"}, ...]
        - collections (list, 可选): 要添加到的分类名列表 ["华南新元古", "Perusal"]
        
        返回: dict {"key": "ABC123", "version": 1} 或 raise
        """
        # 构建 Zotero 模板
        template = self.zot.item_template("journalArticle")

        # 标题
        title = metadata.get("title", "Untitled")
        template["title"] = title

        # 摘要
        if metadata.get("abstractNote"):
            template["abstractNote"] = metadata["abstractNote"]

        # 日期
        if metadata.get("date"):
            template["date"] = metadata["date"]

        # 期刊信息
        for field in ["publicationTitle", "volume", "issue", "pages", "DOI", "ISSN", "URL", "extra"]:
            if metadata.get(field):
                template[field] = metadata[field]

        # 作者
        if metadata.get("creators"):
            template["creators"] = []
            for author in metadata["creators"]:
                creator = {
                    "creatorType": author.get("creatorType", "author"),
                    "firstName": author.get("firstName", ""),
                    "lastName": author.get("lastName", ""),
                }
                template["creators"].append(creator)

        # 标签
        if metadata.get("tags"):
            template["tags"] = []
            for tag in metadata["tags"]:
                if isinstance(tag, str):
                    template["tags"].append({"tag": tag})
                elif isinstance(tag, dict):
                    template["tags"].append(tag)

        # 创建条目
        resp = self.zot.create_items([template])
        result = resp.get("success", {})

        item_key = result.get("0", None)

        # 添加到分类
        if item_key and metadata.get("collections"):
            for col_name in metadata["collections"]:
                try:
                    self.add_to_collection(item_key, col_name)
                except Exception as e:
                    print(f"  ⚠️ 添加到分类 '{col_name}' 失败: {e}")

        return {
            "key": item_key,
            "title": title,
            "status": "created",
            "hint": "Zotero 客户端将在几秒内同步显示"
        }

    def add_note(self, parent_key, note_text, title=""):
        """
        给一篇文献添加笔记。
        
        参数:
        - parent_key (str): 父文献的 Zotero key（如 "2Y5E2SHV"）
        - note_text (str): 笔记内容（支持 HTML）
        - title (str, 可选): 笔记标题
        
        返回: {"key": "...", "status": "created"}
        """
        # 获取父条目版本
        parent = self.zot.item(parent_key)

        # 创建笔记
        note_item = self.zot.item_template("note")
        note_item["note"] = note_text

        # 添加笔记到父条目下
        resp = self.zot.create_items([note_item], parentid=parent_key)

        result = resp.get("success", {})
        note_key = result.get("0", None)

        return {
            "key": note_key,
            "parent_key": parent_key,
            "status": "created",
            "hint": "笔记已同步到 Zotero"
        }

    # ── 标签 ──

    def add_tag(self, item_key, tag_name):
        """
        给一篇文献添加标签。
        
        参数:
        - item_key (str): 文献的 Zotero key
        - tag_name (str): 标签名
        
        返回: {"status": "updated"}
        """
        item = self.zot.item(item_key)
        existing_tags = item.get("data", {}).get("tags", [])

        # 检查是否已存在
        existing_names = {t.get("tag", "") for t in existing_tags}
        if tag_name in existing_names:
            return {"status": "already_exists", "tag": tag_name}

        # pyzotero 有专门的 add_tags 方法
        self.zot.add_tags(item, tag_name)

        return {"status": "updated", "tag": tag_name}

    def remove_tag(self, item_key, tag_name):
        """移除标签"""
        item = self.zot.item(item_key)
        self.zot.delete_tags(item, tag_name)
        return {"status": "removed", "tag": tag_name}

    # ── 分类 ──

    def create_collection(self, name, parent_collection=None):
        """
        创建新分类。
        
        参数:
        - name (str): 分类名
        - parent_collection (str, 可选): 父分类名（用于嵌套）
        """
        resp = self.zot.create_collections([{"name": name, "parentCollection": parent_collection or False}])
        return {"name": name, "status": "created", "response": str(resp)[:200]}

    def add_to_collection(self, item_key, collection_name):
        """
        将文献添加到分类。
        若分类不存在会自动创建。
        """
        # 查找 collection key
        collections = self.zot.collections()
        col_key = None
        for col in collections:
            cdata = col.get("data", {})
            if cdata.get("name") == collection_name:
                col_key = col.get("key") or cdata.get("key")
                break

        if not col_key:
            # 自动创建分类
            resp = self.zot.create_collections([{"name": collection_name, "parentCollection": False}])
            created = resp.get("success", {})
            col_key = list(created.values())[0] if created else None
            if not col_key:
                raise ValueError(f"无法创建分类 '{collection_name}'")

        # addto_collection 第二个参数必须是完整 item dict（含 key/version/data.collections）
        item = self.zot.item(item_key)
        self.zot.addto_collection(col_key, item)
        return {"item_key": item_key, "collection": collection_name, "status": "added"}

    # ── 更新文献 ──

    def update_paper(self, item_key, metadata):
        """
        更新一篇文献的元数据。
        metadata 字典同 add_paper()，但只更新提供的字段。
        """
        item = self.zot.item(item_key)
        data = item.get("data", {})

        field_map = {
            "title": "title",
            "abstractNote": "abstractNote",
            "date": "date",
            "publicationTitle": "publicationTitle",
            "volume": "volume",
            "issue": "issue",
            "pages": "pages",
            "DOI": "DOI",
            "ISSN": "ISSN",
            "URL": "url",
            "extra": "extra",
        }

        changed = False
        for meta_key, zot_key in field_map.items():
            if meta_key in metadata and metadata[meta_key] != data.get(zot_key):
                data[zot_key] = metadata[meta_key]
                changed = True

        # 更新作者
        if "creators" in metadata:
            data["creators"] = metadata["creators"]
            changed = True

        if changed:
            # pyzotero update_item 接受 data 内容 (含 key + version)，不接受完整 item 包装
            payload = dict(data)
            payload["key"] = item_key
            payload["version"] = item.get("version", 0)
            self.zot.update_item(payload)
            return {"key": item_key, "status": "updated"}
        else:
            return {"key": item_key, "status": "no_changes"}

    # ── 删除 ──

    def delete_item(self, item_key):
        """删除一个条目（移到回收站）。"""
        self.zot.delete_item(self.zot.item(item_key))
        return {"key": item_key, "status": "trashed"}

    def delete_permanently(self, item_key):
        """永久删除一个条目。"""
        self.zot.delete_item(self.zot.item(item_key), permanent=True)
        return {"key": item_key, "status": "deleted"}

    # ── 批量导入 ──

    def add_papers_batch(self, papers_list):
        """
        批量添加论文。
        papers_list: [metadata1, metadata2, ...]
        返回: {"added": N, "keys": [...]}
        """
        templates = []
        for meta in papers_list:
            template = self.zot.item_template("journalArticle")
            template["title"] = meta.get("title", "Untitled")
            if meta.get("abstractNote"):
                template["abstractNote"] = meta["abstractNote"]
            if meta.get("date"):
                template["date"] = meta["date"]
            if meta.get("publicationTitle"):
                template["publicationTitle"] = meta["publicationTitle"]
            if meta.get("DOI"):
                template["DOI"] = meta["DOI"]
            if meta.get("URL"):
                template["URL"] = meta["URL"]
            if meta.get("volume"):
                template["volume"] = meta["volume"]
            if meta.get("pages"):
                template["pages"] = meta["pages"]
            if meta.get("creators"):
                template["creators"] = meta["creators"]
            templates.append(template)

        resp = self.zot.create_items(templates)
        success = resp.get("success", {})
        return {
            "added": len(success),
            "total": len(papers_list),
            "keys": list(success.values())
        }


# ═══════════════════════════════════════════
# ZoteroBridge — 统一入口
# ═══════════════════════════════════════════

class ZoteroBridge:
    """Hermes ↔ Zotero 统一桥梁（读+写）。"""

    def __init__(self):
        self.reader = SQLiteReader()
        self._writer = None

    @property
    def writer(self):
        if self._writer is None:
            self._writer = ZoteroWriter()
        return self._writer

    def can_write(self):
        """是否已配置 API key，可以执行写操作"""
        return self.reader.has_api_key_configured()

    # ── 读操作（直接代理） ──

    def stats(self):
        return self.reader.stats()

    def collections(self):
        return self.reader.collections()

    def recent(self, limit=10):
        return self.reader.recent(limit)

    def top_tags(self, limit=20):
        return self.reader.top_tags(limit)

    def search(self, keyword, limit=20, search_in="all"):
        return self.reader.search(keyword, limit, search_in)

    def by_collection(self, collection_name, limit=50):
        return self.reader.by_collection(collection_name, limit)

    def get_paper(self, item_key):
        return self.reader.get_paper(item_key)

    def get_notes(self, item_key):
        return self.reader.get_notes(item_key)

    # ── 写操作（代理到 writer） ──

    def add_paper(self, metadata):
        return self.writer.add_paper(metadata)

    def add_note(self, parent_key, note_text, title=""):
        return self.writer.add_note(parent_key, note_text, title)

    def add_tag(self, item_key, tag_name):
        return self.writer.add_tag(item_key, tag_name)

    def remove_tag(self, item_key, tag_name):
        return self.writer.remove_tag(item_key, tag_name)

    def create_collection(self, name, parent_collection=None):
        return self.writer.create_collection(name, parent_collection)

    def add_to_collection(self, item_key, collection_name):
        return self.writer.add_to_collection(item_key, collection_name)

    def update_paper(self, item_key, metadata):
        return self.writer.update_paper(item_key, metadata)

    def delete_item(self, item_key):
        return self.writer.delete_item(item_key)

    def add_papers_batch(self, papers_list):
        return self.writer.add_papers_batch(papers_list)

    def close(self):
        self.reader.close()


# ═══════════════════════════════════════════
# API Key 配置助手
# ═══════════════════════════════════════════

def setup_api_key():
    """交互式配置 Zotero API key。"""
    print("""
╔══════════════════════════════════════════════╗
║   Hermes ↔ Zotero API Key 配置向导          ║
╠══════════════════════════════════════════════╣
║                                              ║
║  步骤 1: 访问 https://www.zotero.org/settings/keys
║  步骤 2: 点击 "Create New Private Key"
║  步骤 3: 勾选:
║     ☑ Allow library access
║     ☑ Allow notes access
║     ☑ Allow write access (如果需要修改/删除)
║  步骤 4: 复制生成的 API key
║  步骤 5: 在页面顶部找到你的 User ID（一串数字）
║                                              ║
║  然后运行:                                   ║
║    hermes config set zotero.api_key '你的key'
║    hermes config set zotero.user_id '你的ID' ║
║                                              ║
╚══════════════════════════════════════════════╝
""")
    return {
        "help_url": "https://www.zotero.org/settings/keys",
        "command_api_key": "hermes config set zotero.api_key '你的key'",
        "command_user_id": "hermes config set zotero.user_id '你的ID'",
    }


# ═══════════════════════════════════════════════
# 快速测试
# ═══════════════════════════════════════════════
if __name__ == "__main__":
    z = ZoteroBridge()
    print("✅ Zotero Bridge v2.0 已连接")

    # 读
    stats = z.stats()
    print(f"   文献: {stats['total_items']} | 期刊: {stats['journals']} | PDF: {stats['PDFs']} | 笔记: {stats['notes']}")

    # 写能力
    if z.can_write():
        print("✏️  写操作: ✅ 已配置")
    else:
        print("✏️  写操作: ⚠️ 未配置 API key（只读模式）")
        print(f"   配置方法: python -c 'from bridge import setup_api_key; setup_api_key()'")

    # 搜索
    results = z.search("古地磁 华南", limit=2)
    print(f"\n📚 搜索 '古地磁 华南' → {len(results)} 结果 (共 {stats['total_items']} 篇)")

    z.close()
