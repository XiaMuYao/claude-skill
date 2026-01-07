#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
会议记录解析器 (Meeting Record Parser)

功能：
- 解析多种格式的会议记录（对话、笔记、转写）
- 识别发言人、时间戳、内容
- 初步分类和结构化输出
- 支持 JSON 和 Markdown 格式输出

使用方式：
    python parse_meeting.py input.txt
    python parse_meeting.py input.txt --format json
"""

import json
import re
import sys
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, asdict
from enum import Enum


class ContentType(Enum):
    """内容类型分类"""
    SPEAKER = "speaker"  # 发言
    DECISION = "decision"  # 决策
    ACTION = "action"  # 行动项
    DISCUSSION = "discussion"  # 讨论
    QUESTION = "question"  # 问题
    CONSENSUS = "consensus"  # 共识
    OTHER = "other"  # 其他


@dataclass
class MeetingEntry:
    """会议条目"""
    timestamp: Optional[str]  # 时间戳
    speaker: Optional[str]  # 发言人
    content: str  # 内容
    content_type: ContentType  # 内容类型
    line_number: int  # 行号


class MeetingParser:
    """会议记录解析器"""

    # 常见的发言人标记模式
    SPEAKER_PATTERNS = [
        r"^([A-Za-z0-9\u4e00-\u9fff]+)[\s：:](.+)$",  # 中文冒号或英文冒号
        r"^【([^】]+)】(.+)$",  # 【】格式
        r"^\*\*([^\*]+)\*\*[\s：:](.+)$",  # Markdown 加粗
    ]

    # 时间戳模式
    TIMESTAMP_PATTERNS = [
        r"(\d{1,2}:\d{2}(?::\d{2})?)",  # HH:MM 或 HH:MM:SS
        r"\[(\d{1,2}:\d{2})\]",  # [HH:MM]
        r"\((\d{1,2}:\d{2})\)",  # (HH:MM)
    ]

    # 决策关键词
    DECISION_KEYWORDS = [
        "决定", "决议", "approved", "decision",
        "同意", "批准", "通过", "accept",
        "resolved", "确认", "confirm"
    ]

    # 行动项关键词
    ACTION_KEYWORDS = [
        "负责", "需要", "应该", "will do",
        "发送", "提交", "完成", "implement",
        "arrange", "coordinate", "responsible"
    ]

    # 问题关键词
    QUESTION_KEYWORDS = [
        "问题", "问", "怎样", "如何", "为什么",
        "question", "issue", "concern", "why", "how"
    ]

    def __init__(self):
        self.entries: List[MeetingEntry] = []

    def parse_file(self, file_path: str) -> List[MeetingEntry]:
        """解析会议记录文件"""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        return self.parse_text(content)

    def parse_text(self, text: str) -> List[MeetingEntry]:
        """解析会议记录文本"""
        self.entries = []
        lines = text.strip().split('\n')

        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue

            # 尝试解析为标准格式（发言人：内容）
            speaker_match = self._extract_speaker(line)
            if speaker_match:
                speaker, content = speaker_match
                timestamp = self._extract_timestamp(content)
                if timestamp:
                    content = content.replace(f"[{timestamp}]", "").replace(
                        f"({timestamp})", "").strip()

                entry = MeetingEntry(
                    timestamp=timestamp,
                    speaker=speaker,
                    content=content,
                    content_type=self._classify_content(content),
                    line_number=line_num
                )
                self.entries.append(entry)
            else:
                # 作为非结构化内容处理
                timestamp = self._extract_timestamp(line)
                entry = MeetingEntry(
                    timestamp=timestamp,
                    speaker=None,
                    content=line.replace(f"[{timestamp}]", "").replace(
                        f"({timestamp})", "").strip() if timestamp else line,
                    content_type=self._classify_content(line),
                    line_number=line_num
                )
                self.entries.append(entry)

        return self.entries

    def _extract_speaker(self, text: str) -> Optional[Tuple[str, str]]:
        """提取发言人"""
        for pattern in self.SPEAKER_PATTERNS:
            match = re.match(pattern, text)
            if match:
                speaker = match.group(1).strip()
                content = match.group(2).strip()
                return speaker, content
        return None

    def _extract_timestamp(self, text: str) -> Optional[str]:
        """提取时间戳"""
        for pattern in self.TIMESTAMP_PATTERNS:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        return None

    def _classify_content(self, content: str) -> ContentType:
        """分类内容类型"""
        content_lower = content.lower()

        # 检查决策
        for keyword in self.DECISION_KEYWORDS:
            if keyword.lower() in content_lower:
                return ContentType.DECISION

        # 检查行动项
        for keyword in self.ACTION_KEYWORDS:
            if keyword.lower() in content_lower:
                return ContentType.ACTION

        # 检查问题
        for keyword in self.QUESTION_KEYWORDS:
            if keyword.lower() in content_lower or content.endswith("?"):
                return ContentType.QUESTION

        # 检查共识
        if any(kw in content_lower for kw in ["共识", "一致", "consensus"]):
            return ContentType.CONSENSUS

        # 默认为讨论
        return ContentType.DISCUSSION

    def group_by_speaker(self) -> Dict[str, List[MeetingEntry]]:
        """按发言人分组"""
        grouped = {}
        for entry in self.entries:
            if entry.speaker:
                if entry.speaker not in grouped:
                    grouped[entry.speaker] = []
                grouped[entry.speaker].append(entry)
        return grouped

    def group_by_type(self) -> Dict[ContentType, List[MeetingEntry]]:
        """按内容类型分组"""
        grouped = {}
        for content_type in ContentType:
            grouped[content_type] = [e for e in self.entries if e.content_type == content_type]
        return grouped

    def extract_participants(self) -> List[str]:
        """提取参与人员列表"""
        participants = set()
        for entry in self.entries:
            if entry.speaker:
                participants.add(entry.speaker)
        return sorted(list(participants))

    def extract_decisions(self) -> List[MeetingEntry]:
        """提取决策条目"""
        return [e for e in self.entries if e.content_type == ContentType.DECISION]

    def extract_actions(self) -> List[MeetingEntry]:
        """提取行动项"""
        return [e for e in self.entries if e.content_type == ContentType.ACTION]

    def to_json(self, indent: int = 2) -> str:
        """转换为 JSON 格式"""
        data = {
            "metadata": {
                "total_entries": len(self.entries),
                "participants": self.extract_participants(),
                "decisions_count": len(self.extract_decisions()),
                "actions_count": len(self.extract_actions()),
            },
            "entries": [asdict(e) | {"content_type": e.content_type.value} for e in self.entries],
            "summary": {
                "decisions": [asdict(e) | {"content_type": e.content_type.value} for e in self.extract_decisions()],
                "actions": [asdict(e) | {"content_type": e.content_type.value} for e in self.extract_actions()],
                "participants": self.extract_participants(),
            }
        }
        return json.dumps(data, ensure_ascii=False, indent=indent)

    def to_markdown(self) -> str:
        """转换为 Markdown 格式"""
        lines = []

        # 元数据部分
        lines.append("# 会议记录解析结果\n")
        participants = self.extract_participants()
        lines.append(f"**参与人员**：{', '.join(participants)}\n")
        lines.append(f"**总条目数**：{len(self.entries)}\n")

        # 决策部分
        decisions = self.extract_decisions()
        if decisions:
            lines.append("## 关键决策\n")
            for i, decision in enumerate(decisions, 1):
                lines.append(f"{i}. **{decision.speaker or '未知'}**：{decision.content}")
                if decision.timestamp:
                    lines.append(f"   - 时间：{decision.timestamp}")
                lines.append("")

        # 行动项部分
        actions = self.extract_actions()
        if actions:
            lines.append("## 行动项\n")
            for i, action in enumerate(actions, 1):
                lines.append(
                    f"{i}. **{action.speaker or '未知'}**：{action.content}")
                if action.timestamp:
                    lines.append(f"   - 时间：{action.timestamp}")
                lines.append("")

        # 完整记录
        lines.append("## 完整记录\n")
        for entry in self.entries:
            prefix = f"**{entry.speaker}**" if entry.speaker else "*匿名*"
            timestamp_str = f" [{entry.timestamp}]" if entry.timestamp else ""
            type_badge = f" `{entry.content_type.value}`" if entry.content_type != ContentType.DISCUSSION else ""
            lines.append(f"{prefix}{timestamp_str}{type_badge}：{entry.content}\n")

        return "\n".join(lines)


def main():
    """主程序"""
    if len(sys.argv) < 2:
        print("用法：python parse_meeting.py <输入文件> [--format json|markdown]")
        print("\n示例：")
        print("  python parse_meeting.py meeting.txt")
        print("  python parse_meeting.py meeting.txt --format json")
        sys.exit(1)

    input_file = sys.argv[1]
    output_format = "markdown"

    if len(sys.argv) > 2 and sys.argv[2] == "--format":
        if len(sys.argv) > 3:
            output_format = sys.argv[3]

    # 检查文件是否存在
    if not Path(input_file).exists():
        print(f"错误：文件不存在 - {input_file}")
        sys.exit(1)

    # 解析文件
    parser = MeetingParser()
    try:
        parser.parse_file(input_file)
    except Exception as e:
        print(f"解析错误：{e}")
        sys.exit(1)

    # 输出结果
    if output_format.lower() == "json":
        print(parser.to_json())
    else:
        print(parser.to_markdown())


if __name__ == "__main__":
    main()
