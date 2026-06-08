#!/usr/bin/env python3
"""
高考志愿录取概率计算模型
基于位次法和历史数据计算录取概率
"""

import json
import math
from dataclasses import dataclass
from typing import Optional
from pathlib import Path


@dataclass
class AdmissionData:
    """院校录取数据"""
    university: str          # 院校名称
    province: str            # 省份
    year: int                # 年份
    min_rank: int            # 最低位次
    max_rank: Optional[int]  # 最高位次（如有）
    avg_rank: Optional[int]  # 平均位次
    plan_count: int          # 招生计划数
    actual_count: Optional[int]  # 实际录取数
    min_score: Optional[int] = None
    major_scores: Optional[dict] = None  # 专业分数线


@dataclass
class AdmissionResult:
    """录取概率计算结果"""
    university: str
    probability: float       # 录取概率 0-100
    risk_level: str          # 风险等级
    rank_gap: int            # 位次差距
    recommend_category: str  # 推荐类别：冲/稳/保
    notes: list              # 备注说明


class AdmissionCalculator:
    """录取概率计算器"""

    # 风险等级阈值
    RISK_THRESHOLDS = {
        "极高风险": (0, 15),
        "高风险": (15, 30),
        "中等风险": (30, 50),
        "较低风险": (50, 70),
        "低风险": (70, 85),
        "极低风险": (85, 100),
    }

    # 推荐类别对应的概率范围
    CATEGORY_THRESHOLDS = {
        "冲": (10, 35),
        "稳": (40, 75),
        "保": (80, 98),
    }

    def __init__(self):
        """初始化计算器"""
        self.historical_data = {}  # 历史数据缓存

    def load_historical_data(self, data: list):
        """
        加载历史录取数据
        
        Args:
            data: AdmissionData 对象列表
        """
        for record in data:
            key = (record.university, record.province)
            if key not in self.historical_data:
                self.historical_data[key] = []
            self.historical_data[key].append(record)

    def load_from_json(self, file_path: str):
        """
        从 JSON 文件加载历史数据
        
        Args:
            file_path: JSON 文件路径
        """
        with open(file_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        
        for item in raw_data:
            record = AdmissionData(
                university=item["university"],
                province=item["province"],
                year=item["year"],
                min_rank=item["min_rank"],
                max_rank=item.get("max_rank"),
                avg_rank=item.get("avg_rank"),
                plan_count=item.get("plan_count", 0),
                actual_count=item.get("actual_count"),
                min_score=item.get("min_score"),
                major_scores=item.get("major_scores")
            )
            self.load_historical_data([record])

    def calculate_probability(
        self,
        university: str,
        province: str,
        student_rank: int,
        plan_count: Optional[int] = None,
        strategy: str = "conservative"
    ) -> AdmissionResult:
        """
        计算录取概率
        
        Args:
            university: 院校名称
            province: 省份
            student_rank: 考生位次
            plan_count: 当年招生计划数（可选，用于更精确计算）
            strategy: 策略类型 - conservative(保守) / balanced(平衡) / aggressive(激进)
            
        Returns:
            AdmissionResult 对象
        """
        key = (university, province)
        history = self.historical_data.get(key, [])
        
        notes = []
        
        if not history:
            # 没有历史数据，使用估算
            return AdmissionResult(
                university=university,
                probability=50.0,  # 默认 50%
                risk_level="未知",
                rank_gap=0,
                recommend_category="待定",
                notes=["⚠️ 缺少历史数据，概率为估算值，请参考其他来源"]
            )
        
        # 计算历史平均位次和波动
        min_ranks = [r.min_rank for r in history]
        avg_historical_rank = sum(min_ranks) / len(min_ranks)
        
        # 计算位次波动（标准差）
        if len(min_ranks) > 1:
            variance = sum((r - avg_historical_rank) ** 2 for r in min_ranks) / len(min_ranks)
            std_dev = math.sqrt(variance)
        else:
            std_dev = avg_historical_rank * 0.1  # 默认 10% 波动
        
        # 位次差距
        rank_gap = student_rank - avg_historical_rank
        rank_gap_ratio = rank_gap / avg_historical_rank if avg_historical_rank > 0 else 0
        
        # 检测"大小年"现象
        is_wave_pattern = self._detect_wave_pattern(min_ranks)
        if is_wave_pattern:
            notes.append("📊 检测到明显的大小年波动，建议参考多年平均值")
            # 根据大小年调整权重
            last_year_rank = min_ranks[0] if min_ranks else avg_historical_rank
            # 如果去年是"大年"（位次靠前），今年可能是"小年"
            if last_year_rank < avg_historical_rank:
                notes.append("📉 去年可能是'大年'，今年录取位次可能下降")
                avg_historical_rank = avg_historical_rank * 1.1  # 调整 10%
            else:
                notes.append("📈 去年可能是'小年'，今年录取位次可能上升")
                avg_historical_rank = avg_historical_rank * 0.95
        
        # 检查招生计划变化
        if plan_count and history:
            last_plan = history[0].plan_count
            if last_plan > 0:
                plan_change_ratio = (plan_count - last_plan) / last_plan
                if abs(plan_change_ratio) > 0.2:
                    if plan_change_ratio > 0:
                        notes.append(f"📈 今年招生计划增加 {plan_change_ratio:.0%}，录取位次可能下降")
                        avg_historical_rank *= (1 + plan_change_ratio * 0.5)  # 扩招影响
                    else:
                        notes.append(f"📉 今年招生计划减少 {abs(plan_change_ratio):.0%}，录取位次可能上升")
                        avg_historical_rank *= (1 + plan_change_ratio * 0.5)  # 缩招影响
        
        # 策略系数调整
        strategy_coefficients = {
            "conservative": {"z_score_factor": 1.5, "probability_cap": 95},
            "balanced": {"z_score_factor": 1.0, "probability_cap": 98},
            "aggressive": {"z_score_factor": 0.8, "probability_cap": 99},
        }
        strategy_params = strategy_coefficients.get(strategy, strategy_coefficients["balanced"])
        
        # 计算 Z-Score（标准化分数）
        if std_dev > 0:
            z_score = rank_gap / std_dev
        else:
            z_score = 0
        
        # 使用正态分布 CDF 计算概率
        # P(录取) = P(考生位次 >= 录取位次) = P(X <= student_rank)
        probability = self._normal_cdf(z_score / strategy_params["z_score_factor"]) * 100
        
        # 限制概率范围
        probability = max(1, min(strategy_params["probability_cap"], probability))
        
        # 确定风险等级
        risk_level = "未知"
        for level, (low, high) in self.RISK_THRESHOLDS.items():
            if low <= probability < high:
                risk_level = level
                break
        
        # 确定推荐类别
        recommend_category = "待定"
        for category, (low, high) in self.CATEGORY_THRESHOLDS.items():
            if low <= probability <= high:
                recommend_category = category
                break
        
        # 特殊情况处理
        if probability < 10:
            recommend_category = "冲刺"
            notes.append("🔴 录取概率极低，仅作为冲刺选择")
        elif probability > 90:
            recommend_category = "保底"
            notes.append("🟢 录取概率很高，适合作为保底志愿")
        
        if len(history) < 3:
            notes.append("⚠️ 历史数据较少（<3年），概率参考价值有限")
        
        return AdmissionResult(
            university=university,
            probability=round(probability, 1),
            risk_level=risk_level,
            rank_gap=round(rank_gap),
            recommend_category=recommend_category,
            notes=notes
        )

    def _normal_cdf(self, x: float) -> float:
        """
        标准正态分布累积分布函数（近似计算）
        使用 Abramowitz and Stegun 近似公式
        """
        # 常数
        a1 = 0.254829592
        a2 = -0.284496736
        a3 = 1.421413741
        a4 = -1.453152027
        a5 = 1.061405429
        p = 0.3275911
        
        # 保存符号
        sign = 1 if x >= 0 else -1
        x = abs(x) / math.sqrt(2)
        
        # 近似计算
        t = 1.0 / (1.0 + p * x)
        y = 1.0 - (((((a5 * t + a4) * t) + a3) * t + a2) * t + a1) * t * math.exp(-x * x)
        
        return 0.5 * (1.0 + sign * y)

    def _detect_wave_pattern(self, ranks: list) -> bool:
        """
        检测是否呈现大小年波动模式
        """
        if len(ranks) < 3:
            return False
        
        # 计算相邻年份的变化方向
        directions = []
        for i in range(len(ranks) - 1):
            if ranks[i] < ranks[i + 1]:
                directions.append(1)  # 位次下降（竞争加剧）
            elif ranks[i] > ranks[i + 1]:
                directions.append(-1)  # 位次上升（竞争减弱）
            else:
                directions.append(0)
        
        # 检测是否交替变化
        alternations = 0
        for i in range(len(directions) - 1):
            if directions[i] != 0 and directions[i] != directions[i + 1]:
                alternations += 1
        
        # 如果超过一半是交替的，认为有大小年
        return alternations > len(directions) / 2

    def batch_calculate(
        self,
        universities: list,
        province: str,
        student_rank: int,
        strategy: str = "balanced"
    ) -> list:
        """
        批量计算多所院校的录取概率
        
        Args:
            universities: 院校名称列表
            province: 省份
            student_rank: 考生位次
            strategy: 策略类型
            
        Returns:
            AdmissionResult 列表，按概率降序排列
        """
        results = []
        for uni in universities:
            result = self.calculate_probability(
                university=uni,
                province=province,
                student_rank=student_rank,
                strategy=strategy
            )
            results.append(result)
        
        # 按概率降序排列
        results.sort(key=lambda x: x.probability, reverse=True)
        return results

    def generate_report(
        self,
        results: list,
        student_rank: int,
        student_score: Optional[int] = None
    ) -> str:
        """
        生成志愿分析报告
        
        Args:
            results: AdmissionResult 列表
            student_rank: 考生位次
            student_score: 考生分数（可选）
            
        Returns:
            格式化的报告字符串
        """
        report = []
        report.append("=" * 60)
        report.append("高考志愿录取概率分析报告")
        report.append("=" * 60)
        report.append(f"\n考生位次: 第 {student_rank} 名")
        if student_score:
            report.append(f"考生分数: {student_score} 分")
        report.append(f"\n分析院校数量: {len(results)} 所")
        
        # 按类别分组
        categories = {"冲": [], "稳": [], "保": [], "冲刺": [], "保底": [], "待定": []}
        for r in results:
            categories[r.recommend_category].append(r)
        
        # 输出各类别
        category_icons = {
            "冲": "🔴", "稳": "🟢", "保": "🔵",
            "冲刺": "🔴", "保底": "🟢", "待定": "⚪"
        }
        
        for category in ["冲刺", "冲", "稳", "保", "保底", "待定"]:
            items = categories.get(category, [])
            if not items:
                continue
            
            icon = category_icons.get(category, "⚪")
            report.append(f"\n{icon} {category}（{len(items)} 所）")
            report.append("-" * 50)
            report.append(f"{'院校名称':<15} {'概率':>8} {'位次差':>10} {'风险等级':<10}")
            report.append("-" * 50)
            
            for r in items:
                report.append(
                    f"{r.university:<15} {r.probability:>7.1f}% {r.rank_gap:>10} {r.risk_level:<10}"
                )
                
                # 添加备注
                if r.notes:
                    for note in r.notes:
                        report.append(f"    {note}")
        
        # 添加统计信息
        report.append("\n" + "=" * 60)
        report.append("统计摘要")
        report.append("=" * 60)
        
        total = len(results)
        if total > 0:
            probs = [r.probability for r in results]
            report.append(f"平均录取概率: {sum(probs)/total:.1f}%")
            report.append(f"最高概率: {max(probs):.1f}% ({max(results, key=lambda x: x.probability).university})")
            report.append(f"最低概率: {min(probs):.1f}% ({min(results, key=lambda x: x.probability).university})")
            
            high_prob = sum(1 for p in probs if p >= 70)
            report.append(f"高概率院校（≥70%）: {high_prob} 所")
        
        # 添加风险提示
        report.append("\n" + "=" * 60)
        report.append("⚠️ 风险提示")
        report.append("=" * 60)
        report.append("1. 以上概率基于历史数据估算，仅供参考")
        report.append("2. 实际录取受当年报考人数、试卷难度等多因素影响")
        report.append("3. 建议结合官方招生计划和一分一段表综合判断")
        report.append("4. 最终决策请参考省教育考试院官方数据")
        
        return "\n".join(report)


def create_sample_historical_data():
    """创建示例历史数据文件"""
    sample_data = [
        {
            "university": "示例大学A",
            "province": "山东",
            "year": 2024,
            "min_rank": 10000,
            "max_rank": 12000,
            "avg_rank": 11000,
            "plan_count": 100,
            "actual_count": 105
        },
        {
            "university": "示例大学A",
            "province": "山东",
            "year": 2023,
            "min_rank": 9500,
            "max_rank": 11000,
            "avg_rank": 10200,
            "plan_count": 95,
            "actual_count": 98
        },
        {
            "university": "示例大学A",
            "province": "山东",
            "year": 2022,
            "min_rank": 10500,
            "max_rank": 12500,
            "avg_rank": 11500,
            "plan_count": 100,
            "actual_count": 100
        },
        {
            "university": "示例大学B",
            "province": "山东",
            "year": 2024,
            "min_rank": 20000,
            "plan_count": 200,
            "actual_count": 210
        },
        {
            "university": "示例大学B",
            "province": "山东",
            "year": 2023,
            "min_rank": 18000,
            "plan_count": 190,
            "actual_count": 195
        },
        {
            "university": "示例大学B",
            "province": "山东",
            "year": 2022,
            "min_rank": 21000,
            "plan_count": 200,
            "actual_count": 200
        }
    ]
    
    cache_dir = Path(__file__).parent / "cache"
    cache_dir.mkdir(exist_ok=True)
    
    filepath = cache_dir / "sample_admission_history.json"
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(sample_data, f, ensure_ascii=False, indent=2)
    
    print(f"示例历史数据已保存到: {filepath}")
    return filepath


def main():
    """命令行入口"""
    import sys
    
    if len(sys.argv) < 2:
        print("""
用法:
    python admission_probability.py demo                    # 生成示例数据
    python admission_probability.py calc <history_file> <university> <province> <rank>
    python admission_probability.py batch <history_file> <universities_file> <province> <rank>
        """)
        return
    
    command = sys.argv[1]
    
    if command == "demo":
        create_sample_historical_data()
        
    elif command == "calc" and len(sys.argv) >= 6:
        history_file = sys.argv[2]
        university = sys.argv[3]
        province = sys.argv[4]
        rank = int(sys.argv[5])
        
        calc = AdmissionCalculator()
        calc.load_from_json(history_file)
        
        result = calc.calculate_probability(university, province, rank)
        
        print(f"\n院校: {result.university}")
        print(f"录取概率: {result.probability}%")
        print(f"风险等级: {result.risk_level}")
        print(f"位次差距: {result.rank_gap}")
        print(f"推荐类别: {result.recommend_category}")
        if result.notes:
            print("备注:")
            for note in result.notes:
                print(f"  {note}")
    
    elif command == "batch" and len(sys.argv) >= 6:
        history_file = sys.argv[2]
        universities_file = sys.argv[3]
        province = sys.argv[4]
        rank = int(sys.argv[5])
        
        with open(universities_file, "r", encoding="utf-8") as f:
            universities = json.load(f)
        
        calc = AdmissionCalculator()
        calc.load_from_json(history_file)
        
        results = calc.batch_calculate(universities, province, rank)
        report = calc.generate_report(results, rank)
        print(report)
    
    else:
        print("参数错误，请查看帮助")


if __name__ == "__main__":
    main()
