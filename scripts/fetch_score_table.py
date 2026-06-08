#!/usr/bin/env python3
"""
高考一分一段表解析工具
纯 Python 标准库实现，无需外部依赖
"""

import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


class ScoreTableParser:
    """一分一段表解析器"""

    def __init__(self, cache_dir: Optional[str] = None):
        """
        初始化解析器
        
        Args:
            cache_dir: 缓存目录，默认为脚本同目录下的 cache 文件夹
        """
        self.cache_dir = Path(cache_dir) if cache_dir else Path(__file__).parent / "cache"
        self.cache_dir.mkdir(exist_ok=True)

    def load_from_json(self, file_path: str) -> dict:
        """
        从本地 JSON 文件加载一分一段表数据
        
        Args:
            file_path: JSON 文件路径
            
        Returns:
            解析后的数据字典
        """
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save_to_json(self, data: dict, output_path: Optional[str] = None) -> str:
        """
        保存数据到 JSON 文件
        
        Args:
            data: 一分一段表数据
            output_path: 输出路径，如果为 None 则自动生成
            
        Returns:
            保存的文件路径
        """
        if output_path is None:
            filename = f"score_table_{data['province']}_{data['year']}_{data['subject']}.json"
            output_path = self.cache_dir / filename
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        return str(output_path)

    def load_cached(self, province: str, year: int, subject: str) -> Optional[dict]:
        """
        加载缓存的数据
        
        Args:
            province: 省份
            year: 年份
            subject: 科类
            
        Returns:
            缓存的数据，不存在返回 None
        """
        filename = f"score_table_{province}_{year}_{subject}.json"
        filepath = self.cache_dir / filename
        
        if filepath.exists():
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def get_score_rank(self, data: dict, score: int) -> Optional[int]:
        """
        根据分数获取位次
        
        Args:
            data: 一分一段表数据
            score: 分数
            
        Returns:
            位次（累计人数）
        """
        score_str = str(score)
        if score_str in data["scores"]:
            return data["scores"][score_str]["rank"]
        
        # 如果精确分数不存在，找最接近且低于该分数的
        scores = sorted([int(s) for s in data["scores"].keys()])
        if not scores:
            return None
        
        # 找到分数区间
        for s in reversed(scores):
            if s <= score:
                return data["scores"][str(s)]["rank"]
        
        return data["scores"][str(scores[-1])]["rank"]

    def get_rank_score(self, data: dict, rank: int) -> Optional[int]:
        """
        根据位次获取分数
        
        Args:
            data: 一分一段表数据
            rank: 位次
            
        Returns:
            对应的分数
        """
        for score_str, info in data["scores"].items():
            if info["rank"] >= rank:
                return int(score_str)
        return None

    def get_score_range(self, data: dict, score: int, range_points: int = 10) -> list:
        """
        获取分数区间内的所有分数段信息
        
        Args:
            data: 一分一段表数据
            score: 中心分数
            range_points: 上下浮动分数
            
        Returns:
            分数区间内的数据列表
        """
        result = []
        scores = sorted([int(s) for s in data["scores"].keys()], reverse=True)
        
        for s in scores:
            if score - range_points <= s <= score + range_points:
                result.append({
                    "score": s,
                    "count": data["scores"][str(s)]["count"],
                    "rank": data["scores"][str(s)]["rank"]
                })
        
        return result

    def parse_text_table(self, text: str, year: int, province: str, subject: str) -> dict:
        """
        解析文本格式的一分一段表
        
        Args:
            text: 文本内容（制表符或空格分隔）
            year: 年份
            province: 省份
            subject: 科类
            
        Returns:
            解析后的数据字典
        """
        data = {
            "year": year,
            "province": province,
            "subject": subject,
            "fetch_time": datetime.now().isoformat(),
            "scores": {}
        }
        
        lines = text.strip().split("\n")
        
        for line in lines:
            # 跳过表头和空行
            line = line.strip()
            if not line or "分数" in line or "分段" in line or "---" in line:
                continue
            
            # 尝试解析数据行
            parts = line.replace("\t", " ").split()
            
            if len(parts) >= 3:
                try:
                    score = int(parts[0])
                    count = int(parts[1])      # 本段人数
                    cumulative = int(parts[2])  # 累计人数
                    
                    data["scores"][str(score)] = {
                        "count": count,
                        "cumulative": cumulative,
                        "rank": cumulative  # 位次 = 累计人数
                    }
                except (ValueError, IndexError):
                    continue
        
        data["total_students"] = max(s["cumulative"] for s in data["scores"].values()) if data["scores"] else 0
        return data

    def merge_data(self, *datasets) -> dict:
        """
        合并多个数据集（用于多年数据对比）
        
        Args:
            *datasets: 多个一分一段表数据
            
        Returns:
            合并后的数据
        """
        merged = {
            "years": {},
            "comparison": {}
        }
        
        for data in datasets:
            year = data["year"]
            merged["years"][year] = data
        
        # 生成对比数据
        if len(datasets) >= 2:
            years = sorted([d["year"] for d in datasets], reverse=True)
            for score_str in datasets[0]["scores"]:
                score = int(score_str)
                comparison = {"score": score}
                for data in datasets:
                    year = data["year"]
                    if score_str in data["scores"]:
                        comparison[f"rank_{year}"] = data["scores"][score_str]["rank"]
                
                merged["comparison"][score_str] = comparison
        
        return merged


def create_sample_data():
    """创建示例数据文件"""
    sample = {
        "year": 2024,
        "province": "示例省",
        "subject": "理科",
        "fetch_time": datetime.now().isoformat(),
        "total_students": 100000,
        "scores": {
            "700": {"count": 5, "cumulative": 50, "rank": 50},
            "695": {"count": 8, "cumulative": 58, "rank": 58},
            "690": {"count": 15, "cumulative": 200, "rank": 200},
            "685": {"count": 25, "cumulative": 400, "rank": 400},
            "680": {"count": 45, "cumulative": 800, "rank": 800},
            "675": {"count": 65, "cumulative": 1300, "rank": 1300},
            "670": {"count": 100, "cumulative": 2500, "rank": 2500},
            "665": {"count": 140, "cumulative": 4000, "rank": 4000},
            "660": {"count": 200, "cumulative": 6000, "rank": 6000},
            "655": {"count": 280, "cumulative": 8500, "rank": 8500},
            "650": {"count": 400, "cumulative": 12000, "rank": 12000},
            "645": {"count": 500, "cumulative": 16500, "rank": 16500},
            "640": {"count": 700, "cumulative": 22000, "rank": 22000},
            "635": {"count": 850, "cumulative": 28000, "rank": 28000},
            "630": {"count": 1000, "cumulative": 35000, "rank": 35000},
            "625": {"count": 1200, "cumulative": 43000, "rank": 43000},
            "620": {"count": 1500, "cumulative": 52000, "rank": 52000},
            "615": {"count": 1700, "cumulative": 62000, "rank": 62000},
            "610": {"count": 2000, "cumulative": 72000, "rank": 72000},
            "605": {"count": 2200, "cumulative": 83000, "rank": 83000},
            "600": {"count": 2500, "cumulative": 95000, "rank": 95000},
        }
    }
    
    cache_dir = Path(__file__).parent / "cache"
    cache_dir.mkdir(exist_ok=True)
    
    filepath = cache_dir / "sample_score_table.json"
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(sample, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 示例数据已保存到: {filepath}")
    return filepath


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("""
📊 高考一分一段表解析工具

用法:
    python3 fetch_score_table.py demo                         # 生成示例数据
    python3 fetch_score_table.py query <file> <score>         # 查询分数对应位次
    python3 fetch_score_table.py range <file> <score> [range] # 查询分数区间
    python3 fetch_score_table.py info <file>                  # 显示数据概览

示例:
    python3 fetch_score_table.py demo
    python3 fetch_score_table.py query cache/sample_score_table.json 650
    python3 fetch_score_table.py range cache/sample_score_table.json 650 20
        """)
        return
    
    command = sys.argv[1]
    parser = ScoreTableParser()
    
    if command == "demo":
        create_sample_data()
        
    elif command == "query" and len(sys.argv) >= 4:
        file_path = sys.argv[2]
        score = int(sys.argv[3])
        data = parser.load_from_json(file_path)
        rank = parser.get_score_rank(data, score)
        
        if rank:
            print(f"\n📊 查询结果")
            print(f"省份: {data['province']} | 年份: {data['year']} | 科类: {data['subject']}")
            print(f"分数: {score} 分 → 位次: 第 {rank} 名")
            
            # 显示分数区间
            print(f"\n📈 分数区间 [{score-10}, {score+10}] 数据:")
            print(f"{'分数':>8} {'本段人数':>10} {'位次':>10}")
            print("-" * 30)
            for item in parser.get_score_range(data, score, 10):
                marker = " ← 当前" if item["score"] == score else ""
                print(f"{item['score']:>8} {item['count']:>10} {item['rank']:>10}{marker}")
        else:
            print(f"❌ 未找到分数 {score} 对应的数据")
        
    elif command == "range" and len(sys.argv) >= 4:
        file_path = sys.argv[2]
        score = int(sys.argv[3])
        range_points = int(sys.argv[4]) if len(sys.argv) > 4 else 10
        data = parser.load_from_json(file_path)
        result = parser.get_score_range(data, score, range_points)
        
        print(f"\n📊 分数区间 [{score-range_points}, {score+range_points}] 数据")
        print(f"省份: {data['province']} | 年份: {data['year']} | 科类: {data['subject']}")
        print(f"\n{'分数':>8} {'本段人数':>10} {'位次':>10}")
        print("-" * 30)
        for item in result:
            print(f"{item['score']:>8} {item['count']:>10} {item['rank']:>10}")
        
    elif command == "info" and len(sys.argv) >= 3:
        file_path = sys.argv[2]
        data = parser.load_from_json(file_path)
        
        print(f"\n📋 数据概览")
        print(f"省份: {data['province']}")
        print(f"年份: {data['year']}")
        print(f"科类: {data['subject']}")
        print(f"数据更新时间: {data.get('fetch_time', '未知')}")
        
        scores = sorted([int(s) for s in data["scores"].keys()])
        print(f"\n分数范围: {scores[0]} - {scores[-1]}")
        print(f"数据条数: {len(scores)} 个分数段")
        
        if "total_students" in data:
            print(f"总考生数: {data['total_students']:,}")
        
        # 显示头部数据
        print(f"\n🏆 高分段数据 (Top 5):")
        print(f"{'分数':>8} {'本段人数':>10} {'位次':>10}")
        print("-" * 30)
        for score in reversed(scores[-5:]):
            info = data["scores"][str(score)]
            print(f"{score:>8} {info['count']:>10} {info['rank']:>10}")
        
    else:
        print("❌ 参数错误，请查看帮助")
        print("使用 'python3 fetch_score_table.py' 查看帮助信息")


if __name__ == "__main__":
    main()
