#!/usr/bin/env python3
"""
高考志愿MBTI性格测试工具
用于评估考生性格类型，辅助专业推荐
"""

import json
import sys
from pathlib import Path
from typing import Optional


# MBTI四维度定义
MBTI_DIMENSIONS = {
    "EI": {
        "name": "精力来源",
        "E": {"name": "外向 (Extraversion)", "desc": "从与人交往中获取能量"},
        "I": {"name": "内向 (Introversion)", "desc": "从独处中获取能量"}
    },
    "SN": {
        "name": "信息获取",
        "S": {"name": "感觉 (Sensing)", "desc": "关注具体事实和细节"},
        "N": {"name": "直觉 (Intuition)", "desc": "关注可能性和整体模式"}
    },
    "TF": {
        "name": "决策方式",
        "T": {"name": "思考 (Thinking)", "desc": "基于逻辑和客观分析做决定"},
        "F": {"name": "情感 (Feeling)", "desc": "基于价值观和人际影响做决定"}
    },
    "JP": {
        "name": "生活方式",
        "J": {"name": "判断 (Judging)", "desc": "喜欢有计划、有条理的生活"},
        "P": {"name": "感知 (Perceiving)", "desc": "喜欢灵活、随性的生活"}
    }
}

# 测试题目（高考场景优化版，共20题）
QUESTIONS = [
    # E/I 维度（5题）
    {
        "id": 1,
        "dimension": "EI",
        "question": "高考结束后，你更愿意怎么庆祝？",
        "A": {"text": "和同学们一起聚会狂欢", "type": "E"},
        "B": {"text": "和几个好朋友安静地吃顿饭", "type": "I"}
    },
    {
        "id": 2,
        "dimension": "EI",
        "question": "在大学里，你更期待哪种学习方式？",
        "A": {"text": "小组讨论、团队项目", "type": "E"},
        "B": {"text": "独立研究、自主学习", "type": "I"}
    },
    {
        "id": 3,
        "dimension": "EI",
        "question": "周末休息时，你更喜欢？",
        "A": {"text": "参加社团活动或和朋友出去玩", "type": "E"},
        "B": {"text": "在家看书、看电影或玩游戏", "type": "I"}
    },
    {
        "id": 4,
        "dimension": "EI",
        "question": "课堂上，你通常？",
        "A": {"text": "积极发言，喜欢和老师互动", "type": "E"},
        "B": {"text": "安静听讲，有想法时才发言", "type": "I"}
    },
    {
        "id": 5,
        "dimension": "EI",
        "question": "遇到难题时，你更倾向于？",
        "A": {"text": "找同学或老师讨论", "type": "E"},
        "B": {"text": "自己先研究思考", "type": "I"}
    },
    
    # S/N 维度（5题）
    {
        "id": 6,
        "dimension": "SN",
        "question": "你更喜欢哪种类型的课程？",
        "A": {"text": "有明确答案和标准解法的课程（如数学、物理）", "type": "S"},
        "B": {"text": "需要发散思维和创意的课程（如语文、艺术）", "type": "N"}
    },
    {
        "id": 7,
        "dimension": "SN",
        "question": "阅读时，你更关注？",
        "A": {"text": "具体的细节和事实", "type": "S"},
        "B": {"text": "整体含义和深层寓意", "type": "N"}
    },
    {
        "id": 8,
        "dimension": "SN",
        "question": "解决问题时，你更依赖？",
        "A": {"text": "已有的经验和方法", "type": "S"},
        "B": {"text": "新的想法和创新方法", "type": "N"}
    },
    {
        "id": 9,
        "dimension": "SN",
        "question": "你更欣赏哪种人？",
        "A": {"text": "脚踏实地、做事靠谱的人", "type": "S"},
        "B": {"text": "有远见、能提出新想法的人", "type": "N"}
    },
    {
        "id": 10,
        "dimension": "SN",
        "question": "做作业时，你更喜欢？",
        "A": {"text": "按部就班，一步步完成", "type": "S"},
        "B": {"text": "先有整体思路，再填充细节", "type": "N"}
    },
    
    # T/F 维度（5题）
    {
        "id": 11,
        "dimension": "TF",
        "question": "班级讨论时，你更看重？",
        "A": {"text": "方案是否合理、有效", "type": "T"},
        "B": {"text": "方案是否照顾到每个人的感受", "type": "F"}
    },
    {
        "id": 12,
        "dimension": "TF",
        "question": "朋友向你倾诉烦恼时，你通常？",
        "A": {"text": "帮TA分析问题，给出解决方案", "type": "T"},
        "B": {"text": "先表示理解和支持，陪TA一起难过", "type": "F"}
    },
    {
        "id": 13,
        "dimension": "TF",
        "question": "选择专业时，你更看重？",
        "A": {"text": "就业前景和薪资水平", "type": "T"},
        "B": {"text": "是否符合自己的兴趣和价值观", "type": "F"}
    },
    {
        "id": 14,
        "dimension": "TF",
        "question": "评价一个决定是否正确，你更看重？",
        "A": {"text": "是否符合逻辑和事实", "type": "T"},
        "B": {"text": "是否让大家都满意", "type": "F"}
    },
    {
        "id": 15,
        "dimension": "TF",
        "question": "你更愿意从事哪种工作？",
        "A": {"text": "需要严谨分析和判断的工作", "type": "T"},
        "B": {"text": "需要与人打交道、帮助他人的工作", "type": "F"}
    },
    
    # J/P 维度（5题）
    {
        "id": 16,
        "dimension": "JP",
        "question": "对于假期计划，你更喜欢？",
        "A": {"text": "提前规划好每天的行程", "type": "J"},
        "B": {"text": "随性而定，走到哪算哪", "type": "P"}
    },
    {
        "id": 17,
        "dimension": "JP",
        "question": "做作业时，你通常？",
        "A": {"text": "尽早完成，不拖到最后", "type": "J"},
        "B": {"text": "等到deadline前才开始做", "type": "P"}
    },
    {
        "id": 18,
        "dimension": "JP",
        "question": "你的书桌/房间通常是？",
        "A": {"text": "整洁有序，东西摆放整齐", "type": "J"},
        "B": {"text": "比较随意，但自己能找到东西", "type": "P"}
    },
    {
        "id": 19,
        "dimension": "JP",
        "question": "面对考试，你更倾向于？",
        "A": {"text": "制定详细的复习计划并执行", "type": "J"},
        "B": {"text": "根据情况灵活调整复习节奏", "type": "P"}
    },
    {
        "id": 20,
        "dimension": "JP",
        "question": "你更喜欢哪种生活状态？",
        "A": {"text": "一切都在计划之中，有条不紊", "type": "J"},
        "B": {"text": "充满变化和惊喜，不被束缚", "type": "P"}
    }
]

# MBTI类型与专业推荐映射
MBTI_MAJOR_MAPPING = {
    "ISTJ": {
        "name": "检查员型",
        "traits": "踏实、严谨、有责任感、注重细节",
        "top_majors": ["会计学", "审计学", "金融学", "法学", "计算机科学与技术"],
        "good_majors": ["工程管理", "医学检验", "档案学", "统计学", "信息安全"],
        "avoid_majors": ["艺术设计", "表演", "广告学"],
        "work_style": "适合稳定、有明确规则的工作环境"
    },
    "ISFJ": {
        "name": "守护者型",
        "traits": "温暖、细心、有耐心、乐于助人",
        "top_majors": ["护理学", "学前教育", "小学教育", "临床医学", "社会工作"],
        "good_majors": ["图书馆学", "人力资源管理", "药学", "食品科学", "汉语言文学"],
        "avoid_majors": ["市场营销", "创业管理"],
        "work_style": "适合服务他人、有稳定环境的工作"
    },
    "INFJ": {
        "name": "提倡者型",
        "traits": "有洞察力、有理想、关心他人成长",
        "top_majors": ["心理学", "教育学", "哲学", "社会学", "新闻传播学"],
        "good_majors": ["人力资源管理", "公共事业管理", "中国语言文学", "历史学"],
        "avoid_majors": ["会计", "金融工程"],
        "work_style": "适合有使命感、能帮助他人成长的工作"
    },
    "INTJ": {
        "name": "建筑师型",
        "traits": "独立、有远见、逻辑性强、追求效率",
        "top_majors": ["计算机科学", "人工智能", "物理学", "数学", "金融工程"],
        "good_majors": ["自动化", "电子信息工程", "生物科学", "哲学", "战略管理"],
        "avoid_majors": ["护理", "学前教育"],
        "work_style": "适合需要战略思维和独立工作的领域"
    },
    "ISTP": {
        "name": "鉴赏家型",
        "traits": "冷静、务实、善于分析问题、动手能力强",
        "top_majors": ["机械工程", "电子信息", "计算机科学", "土木工程", "刑侦学"],
        "good_majors": ["自动化", "车辆工程", "航空航天", "物理学", "法医学"],
        "avoid_majors": ["市场营销", "公共关系"],
        "work_style": "适合需要动手解决实际问题的工作"
    },
    "ISFP": {
        "name": "探险家型",
        "traits": "温和、敏感、有艺术天赋、享受当下",
        "top_majors": ["艺术设计", "音乐", "美术", "园艺", "食品科学"],
        "good_majors": ["摄影", "动画", "室内设计", "服装设计", "旅游管理"],
        "avoid_majors": ["法学", "金融"],
        "work_style": "适合有美感、能表达自我的工作"
    },
    "INFP": {
        "name": "调停者型",
        "traits": "理想主义、有创意、关心他人、追求意义",
        "top_majors": ["文学", "心理学", "社会学", "哲学", "创意写作"],
        "good_majors": ["新闻学", "教育学", "艺术设计", "人力资源", "翻译"],
        "avoid_majors": ["会计", "工程管理"],
        "work_style": "适合有创造性、能表达价值观的工作"
    },
    "INTP": {
        "name": "逻辑学家型",
        "traits": "好奇心强、善于思考、喜欢理论分析",
        "top_majors": ["数学", "物理学", "计算机科学", "哲学", "经济学"],
        "good_majors": ["人工智能", "统计学", "生物科学", "天文学", "软件工程"],
        "avoid_majors": ["市场营销", "护理"],
        "work_style": "适合需要深度思考和理论研究的工作"
    },
    "ESTP": {
        "name": "企业家型",
        "traits": "精力充沛、务实、喜欢冒险、善于应变",
        "top_majors": ["市场营销", "工商管理", "体育", "金融", "创业管理"],
        "good_majors": ["旅游管理", "新闻学", "表演", "国际贸易", "应急管理"],
        "avoid_majors": ["图书馆学", "档案学"],
        "work_style": "适合充满变化、需要快速决策的工作"
    },
    "ESFP": {
        "name": "表演者型",
        "traits": "热情、友好、喜欢社交、享受生活",
        "top_majors": ["表演", "播音主持", "旅游管理", "酒店管理", "市场营销"],
        "good_majors": ["艺术设计", "音乐", "学前教育", "体育", "公共关系"],
        "avoid_majors": ["会计", "编程"],
        "work_style": "适合与人互动、充满活力的工作"
    },
    "ENFP": {
        "name": "竞选者型",
        "traits": "热情、有创意、善于激励他人、充满可能性",
        "top_majors": ["新闻传播", "广告学", "心理学", "教育学", "创业管理"],
        "good_majors": ["市场营销", "公共关系", "人力资源", "艺术设计", "社会学"],
        "avoid_majors": ["会计", "数据分析"],
        "work_style": "适合需要创意和人际交往的工作"
    },
    "ENTP": {
        "name": "辩论家型",
        "traits": "聪明、有创意、喜欢挑战、善于辩论",
        "top_majors": ["法学", "计算机科学", "创业管理", "哲学", "政治学"],
        "good_majors": ["经济学", "新闻学", "市场营销", "人工智能", "战略咨询"],
        "avoid_majors": ["护理", "档案管理"],
        "work_style": "适合需要创新思维和解决复杂问题的工作"
    },
    "ESTJ": {
        "name": "总经理型",
        "traits": "有组织能力、务实、负责任、注重效率",
        "top_majors": ["工商管理", "会计学", "法学", "工程管理", "金融学"],
        "good_majors": ["行政管理", "人力资源", "市场营销", "物流管理", "公共管理"],
        "avoid_majors": ["艺术", "哲学"],
        "work_style": "适合有明确目标和组织结构的工作"
    },
    "ESFJ": {
        "name": "执政官型",
        "traits": "热心、有责任心、善于社交、关心他人",
        "top_majors": ["教育学", "护理学", "人力资源", "社会工作", "公共关系"],
        "good_majors": ["市场营销", "酒店管理", "旅游管理", "行政管理", "汉语言文学"],
        "avoid_majors": ["编程", "数据分析"],
        "work_style": "适合服务他人、有团队合作的工作"
    },
    "ENFJ": {
        "name": "主人公型",
        "traits": "有魅力、有同理心、善于领导、关心社会",
        "top_majors": ["教育学", "心理学", "公共管理", "新闻传播", "政治学"],
        "good_majors": ["人力资源", "社会学", "市场营销", "国际关系", "工商管理"],
        "avoid_majors": ["会计", "编程"],
        "work_style": "适合领导和帮助他人发展的角色"
    },
    "ENTJ": {
        "name": "指挥官型",
        "traits": "有领导力、有远见、果断、追求效率",
        "top_majors": ["工商管理", "法学", "金融", "计算机科学", "政治学"],
        "good_majors": ["经济学", "工程管理", "战略管理", "人工智能", "公共管理"],
        "avoid_majors": ["艺术", "护理"],
        "work_style": "适合领导角色和战略决策"
    }
}


class MBTITester:
    """MBTI测试器"""
    
    def __init__(self):
        self.questions = QUESTIONS
        self.mbti_mapping = MBTI_MAJOR_MAPPING
    
    def get_all_questions(self) -> list:
        """获取所有测试题目"""
        return self.questions
    
    def get_question_by_id(self, qid: int) -> Optional[dict]:
        """根据ID获取题目"""
        for q in self.questions:
            if q["id"] == qid:
                return q
        return None
    
    def calculate_result(self, answers: dict) -> dict:
        """
        计算MBTI结果
        
        Args:
            answers: 答案字典，格式为 {题号: "A"或"B"}
            
        Returns:
            MBTI结果字典
        """
        # 初始化各维度计数
        counts = {
            "EI": {"E": 0, "I": 0},
            "SN": {"S": 0, "N": 0},
            "TF": {"T": 0, "F": 0},
            "JP": {"J": 0, "P": 0}
        }
        
        # 统计各维度选择
        for qid, answer in answers.items():
            question = self.get_question_by_id(qid)
            if question and answer in question:
                dimension = question["dimension"]
                choice_type = question[answer]["type"]
                counts[dimension][choice_type] += 1
        
        # 确定各维度结果
        mbti_type = ""
        dimension_results = {}
        
        for dim, count in counts.items():
            if count[dim[0]] >= count[dim[1]]:
                result = dim[0]
            else:
                result = dim[1]
            mbti_type += result
            dimension_results[dim] = {
                "result": result,
                "percentage": max(count[dim[0]], count[dim[1]]) / 5 * 100
            }
        
        # 获取类型详情
        type_info = self.mbti_mapping.get(mbti_type, {})
        
        return {
            "mbti_type": mbti_type,
            "type_name": type_info.get("name", "未知类型"),
            "traits": type_info.get("traits", ""),
            "dimension_results": dimension_results,
            "top_majors": type_info.get("top_majors", []),
            "good_majors": type_info.get("good_majors", []),
            "avoid_majors": type_info.get("avoid_majors", []),
            "work_style": type_info.get("work_style", "")
        }
    
    def get_type_description(self, mbti_type: str) -> str:
        """获取MBTI类型的详细描述"""
        if mbti_type not in self.mbti_mapping:
            return "未知类型"
        
        info = self.mbti_mapping[mbti_type]
        
        desc = f"【{mbti_type} - {info['name']}】\n\n"
        desc += f"性格特点：{info['traits']}\n\n"
        desc += f"工作风格：{info['work_style']}\n\n"
        desc += "🎓 推荐专业（首选）：\n"
        for i, major in enumerate(info['top_majors'], 1):
            desc += f"  {i}. {major}\n"
        
        desc += "\n✅ 推荐专业（备选）：\n"
        for i, major in enumerate(info['good_majors'], 1):
            desc += f"  {i}. {major}\n"
        
        desc += "\n⚠️ 不太适合的专业：\n"
        for i, major in enumerate(info['avoid_majors'], 1):
            desc += f"  {i}. {major}\n"
        
        return desc
    
    def generate_report(self, result: dict, student_info: dict = None) -> str:
        """
        生成完整的测试报告
        
        Args:
            result: calculate_result的返回值
            student_info: 考生基本信息（可选）
            
        Returns:
            格式化的报告字符串
        """
        report = []
        report.append("=" * 60)
        report.append("📋 高考志愿MBTI性格测试报告")
        report.append("=" * 60)
        
        if student_info:
            report.append(f"\n👤 考生信息")
            report.append(f"省份：{student_info.get('province', '未填写')}")
            report.append(f"分数：{student_info.get('score', '未填写')}")
            report.append(f"位次：{student_info.get('rank', '未填写')}")
        
        # MBTI结果
        report.append(f"\n🎯 你的MBTI类型：{result['mbti_type']}")
        report.append(f"类型名称：{result['type_name']}")
        report.append(f"性格特点：{result['traits']}")
        
        # 各维度分析
        report.append(f"\n📊 维度分析")
        report.append("-" * 40)
        
        dim_names = {
            "EI": "精力来源",
            "SN": "信息获取",
            "TF": "决策方式",
            "JP": "生活方式"
        }
        
        for dim, detail in result['dimension_results'].items():
            result_letter = detail['result']
            percentage = detail['percentage']
            dim_info = MBTI_DIMENSIONS[dim]
            result_desc = dim_info[result_letter]['desc']
            
            report.append(f"{dim_names[dim]}：{dim_info[result_letter]['name']}")
            report.append(f"  倾向度：{percentage:.0f}%")
            report.append(f"  说明：{result_desc}")
            report.append("")
        
        # 专业推荐
        report.append("🎓 基于性格的专业推荐")
        report.append("=" * 60)
        
        report.append("\n🔴 首选推荐专业：")
        for i, major in enumerate(result['top_majors'], 1):
            report.append(f"  {i}. {major}")
        
        report.append("\n🟡 备选推荐专业：")
        for i, major in enumerate(result['good_majors'], 1):
            report.append(f"  {i}. {major}")
        
        report.append("\n🟢 不太适合的专业：")
        for i, major in enumerate(result['avoid_majors'], 1):
            report.append(f"  {i}. {major}")
        
        report.append(f"\n💼 适合的工作风格：")
        report.append(f"  {result['work_style']}")
        
        # 综合建议
        report.append("\n" + "=" * 60)
        report.append("📝 综合建议")
        report.append("=" * 60)
        report.append("1. MBTI只是参考工具，不是绝对标准")
        report.append("2. 兴趣是最好的老师，性格匹配只是辅助")
        report.append("3. 建议结合分数、位次、就业前景综合考虑")
        report.append("4. 可以咨询学长学姐了解专业真实情况")
        report.append("5. 大学期间还可以转专业、辅修、跨考研究生")
        
        report.append("\n" + "=" * 60)
        report.append("⚠️ 免责声明")
        report.append("=" * 60)
        report.append("本测试仅供参考，不作为志愿填报的唯一依据。")
        report.append("专业选择应综合考虑兴趣、能力、就业、家庭等多方面因素。")
        
        return "\n".join(report)


def create_sample_test():
    """创建示例测试（模拟作答）"""
    tester = MBTITester()
    
    # 模拟答案：偏向INTJ类型
    sample_answers = {
        1: "B",  # I
        2: "B",  # I
        3: "B",  # I
        4: "B",  # I
        5: "B",  # I
        6: "A",  # S
        7: "B",  # N
        8: "B",  # N
        9: "B",  # N
        10: "B", # N
        11: "A", # T
        12: "A", # T
        13: "A", # T
        14: "A", # T
        15: "A", # T
        16: "A", # J
        17: "A", # J
        18: "A", # J
        19: "A", # J
        20: "A", # J
    }
    
    result = tester.calculate_result(sample_answers)
    report = tester.generate_report(result, {
        "province": "山东",
        "score": "620",
        "rank": "15000"
    })
    
    print(report)
    return result


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("""
📋 高考志愿MBTI性格测试工具

用法:
    python3 mbti_test.py questions                 # 显示所有题目
    python3 mbti_test.py question <id>             # 显示指定题目
    python3 mbti_test.py types                     # 显示所有MBTI类型
    python3 mbti_test.py type <mbti_type>          # 显示指定类型详情
    python3 mbti_test.py calc <answers_json>       # 计算结果
    python3 mbti_test.py demo                      # 运行示例测试

示例:
    python3 mbti_test.py questions
    python3 mbti_test.py type INTJ
    python3 mbti_test.py calc '{"1":"B","2":"B","3":"B","4":"B","5":"B","6":"A","7":"B","8":"B","9":"B","10":"B","11":"A","12":"A","13":"A","14":"A","15":"A","16":"A","17":"A","18":"A","19":"A","20":"A"}'
        """)
        return
    
    command = sys.argv[1]
    tester = MBTITester()
    
    if command == "questions":
        print("\n📋 MBTI测试题目（共20题）\n")
        print("=" * 60)
        for q in tester.get_all_questions():
            print(f"\n题目 {q['id']}：{q['question']}")
            print(f"  A. {q['A']['text']}")
            print(f"  B. {q['B']['text']}")
        print("\n" + "=" * 60)
        
    elif command == "question" and len(sys.argv) >= 3:
        qid = int(sys.argv[2])
        q = tester.get_question_by_id(qid)
        if q:
            print(f"\n题目 {q['id']}：{q['question']}")
            print(f"  A. {q['A']['text']}")
            print(f"  B. {q['B']['text']}")
            print(f"  维度：{q['dimension']}")
        else:
            print(f"未找到题目 {qid}")
            
    elif command == "types":
        print("\n📊 16种MBTI类型\n")
        print("=" * 60)
        for mbti_type, info in tester.mbti_mapping.items():
            print(f"{mbti_type} - {info['name']}")
            print(f"  特点：{info['traits']}")
            print(f"  推荐专业：{', '.join(info['top_majors'][:3])}...")
            print()
            
    elif command == "type" and len(sys.argv) >= 3:
        mbti_type = sys.argv[2].upper()
        desc = tester.get_type_description(mbti_type)
        print(desc)
        
    elif command == "calc" and len(sys.argv) >= 3:
        answers = json.loads(sys.argv[2])
        result = tester.calculate_result(answers)
        report = tester.generate_report(result)
        print(report)
        
    elif command == "demo":
        create_sample_test()
        
    else:
        print("参数错误，请查看帮助")


if __name__ == "__main__":
    main()
