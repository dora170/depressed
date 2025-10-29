import streamlit as st
import datetime
import os
import pandas as pd

# ========== 报告生成函数 ==========
def make_sds_report(total_score, answers):
    """
    生成SDS抑郁自评量表PDF报告
    """
    try:
        # 创建报告内容
        timestamp = datetime.datetime.now().strftime("%Y年%m月%d日 %H:%M")
        
        # 计算标准分(原始分×1.25)
        standard_score = total_score * 1.25
        
        report_content = f"""
        抑郁自评量表(SDS)测评报告
        {'='*50}
        
        基本信息：
        • 报告生成时间：{timestamp}
        • 原始总分：{total_score} 分
        • 标准分：{standard_score:.2f} 分
        • 题目数量：20题
        
        {'='*50}
        测评结果解读：
        {'-'*50}
        """
        
        # 结果分级
        if standard_score < 53:
            report_content += """
            【正常范围】
            • 标准分 < 53分
            • 您当前没有明显的抑郁症状
            • 情绪状态在正常范围内
            """
        elif standard_score < 63:
            report_content += """
            【轻度抑郁】
            • 标准分 53-62分
            • 存在轻度抑郁情绪
            • 建议关注情绪变化，适当调节
            """
        elif standard_score < 73:
            report_content += """
            【中度抑郁】
            • 标准分 63-72分
            • 存在明显抑郁症状
            • 建议寻求专业心理帮助
            """
        else:
            report_content += """
            【重度抑郁】
            • 标准分 ≥ 73分
            • 存在严重抑郁症状
            • 建议立即寻求专业治疗
            """
        
        report_content += f"\n{'-'*50}"
        
        # 添加详细答题记录
        report_content += "\n\n详细答题记录：\n"
        for i, (question, answer) in enumerate(answers.items(), 1):
            report_content += f"{i}. {question}: {answer}\n"
        
        # 添加专业建议
        report_content += f"""
        
        {'='*50}
        专业建议：
        1. 建立规律作息，保证充足睡眠
        2. 每天进行适度体育锻炼
        3. 练习正念冥想或深呼吸放松
        4. 与亲友保持社交联系
        5. 如症状持续2周以上，请及时就医
        
        {'='*50}
        重要声明：
        本量表仅为自评工具，不能作为临床诊断依据。
        如有自杀念头或严重抑郁，请立即寻求专业帮助。
        
        心理援助资源：
        • 全国心理援助热线：400-161-9995
        • 北京心理危机干预中心：010-82951332
        
        报告生成时间：{timestamp}
        """
        
        # 创建文件名
        filename = f"SDS_抑郁自评报告_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        return filename, report_content
        
    except Exception as e:
        st.error(f"生成报告时出现错误：{str(e)}")
        return None, None

# ===== 状态管理 =====
if 'step' not in st.session_state:
    st.session_state.step = 1
if 'answers' not in st.session_state:
    st.session_state.answers = {}
if 'total' not in st.session_state:
    st.session_state.total = 0

# ===== 页面配置 =====
st.set_page_config(
    page_title="抑郁自评量表(SDS)",
    page_icon="😔",
    layout="wide"
)

st.title("😔 抑郁自评量表(SDS)")
st.markdown("""
<style>
.st-emotion-cache-16txtl3 {
    padding: 2rem 1rem;
}
</style>
""", unsafe_allow_html=True)
st.markdown("---")

# ===== SDS问题列表 =====
questions = [
    "1. 我感到情绪沮丧，郁闷",
    "2. 我感到早晨心情最好",
    "3. 我要哭或想哭",
    "4. 我夜间睡眠不好",
    "5. 我吃饭像平时一样多",
    "6. 我的性功能正常",
    "7. 我感到体重减轻",
    "8. 我为便秘烦恼",
    "9. 我的心跳比平时快",
    "10. 我无故感到疲劳",
    "11. 我的头脑像往常一样清楚",
    "12. 我做事情像平时一样不感到困难",
    "13. 我坐卧不安，难以保持平静",
    "14. 我对未来感到有希望",
    "15. 我比平时更容易激怒",
    "16. 我觉得决定什么事很容易",
    "17. 我感到自己是有用的和不可缺少的人",
    "18. 我的生活很有意义",
    "19. 假若我死了别人会过得更好",
    "20. 我仍旧喜爱自己平时喜爱的东西"
]

# 反向计分题目(2,5,6,11,12,14,16,17,18,20)
reverse_items = [2,5,6,11,12,14,16,17,18,20]

options = ["没有或很少时间", "小部分时间", "相当多时间", "绝大部分或全部时间"]
scores = [0, 1, 2, 3]  # 正向计分
reverse_scores = [3, 2, 1, 0]  # 反向计分

# ===== 第1步：填写问卷 =====
if st.session_state.step == 1:
    st.header("📝 请根据最近一周的感受选择相应选项")
    st.info("""
    **指导语：**
    请仔细阅读每一条目，根据您**最近一周(包括今天)**的实际感觉，选择最符合您情况的选项。
    请不要过多思考，根据第一感觉回答。
    """)
    
    answers = {}
    
    # 显示所有20个问题
    for i, question in enumerate(questions):
        # 判断是否为反向计分题目
        is_reverse = (i+1) in reverse_items
        
        st.write(f"**{question}**")
        answer = st.radio(
            "",
            options,
            index=0,
            horizontal=True,
            key=f"q_{i}",
            label_visibility="collapsed"
        )
        
        answers[question] = answer
        
        # 在问题之间添加分隔线
        if i < len(questions) - 1:
            st.markdown("---")
    
    # 提交按钮
    if st.button("✅ 提交问卷", type="primary"):
        # 计算总分
        total_score = 0
        for i, (question, answer) in enumerate(answers.items(), 1):
            if i in reverse_items:  # 反向计分题目
                score = reverse_scores[options.index(answer)]
            else:  # 正向计分题目
                score = scores[options.index(answer)]
            total_score += score
        
        # 保存到session state
        st.session_state.answers = answers
        st.session_state.total = total_score
        
        # 保存到CSV文件
        try:
            csv_data = {
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_score": total_score,
                "standard_score": total_score * 1.25
            }
            
            # 添加每个问题的得分
            for i, question in enumerate(questions, 1):
                answer_text = answers.get(question, "没有或很少时间")
                if i in reverse_items:
                    csv_data[f"q{i}"] = reverse_scores[options.index(answer_text)]
                else:
                    csv_data[f"q{i}"] = scores[options.index(answer_text)]
            
            df = pd.DataFrame([csv_data])
            csv_filename = "sds_results.csv"
            file_exists = os.path.exists(csv_filename)
            
            df.to_csv(csv_filename, mode='a', header=not file_exists, index=False)
            
        except Exception as e:
            st.warning(f"数据保存警告：{str(e)}")
        
        st.session_state.step = 2
        st.rerun()

# ===== 第2步：显示结果 =====
elif st.session_state.step == 2:
    total_score = st.session_state.total
    standard_score = total_score * 1.25
    answers = st.session_state.answers
    
    st.header("📊 测评结果")
    
    # 显示总分
    st.success(f"## 您的SDS原始总分是：{total_score} 分")
    st.success(f"## 您的SDS标准分是：{standard_score:.2f} 分")
    
    # 专业结果解读
    st.subheader("🔍 结果解读")
    if standard_score < 53:
        st.info("""
        **正常范围** 🌟
        - 标准分 < 53分
        - 您当前没有明显的抑郁症状
        - 情绪状态在正常范围内
        """)
    elif standard_score < 63:
        st.warning("""
        **轻度抑郁** ⚠️
        - 标准分 53-62分
        - 存在轻度抑郁情绪
        - 建议关注情绪变化，适当调节
        """)
    elif standard_score < 73:
        st.error("""
        **中度抑郁** ❗
        - 标准分 63-72分
        - 存在明显抑郁症状
        - 建议寻求专业心理帮助
        """)
    else:
        st.error("""
        **重度抑郁** ‼️
        - 标准分 ≥ 73分
        - 存在严重抑郁症状
        - 建议立即寻求专业治疗
        """)
    
    st.markdown("---")
    
    # 生成报告
    st.subheader("📄 生成详细报告")
    
    if st.button("🖨️ 生成详细报告", type="primary"):
        with st.spinner("正在生成专业报告，请稍候..."):
            filename, report_content = make_sds_report(total_score, answers)
            
            if report_content:
                st.success("✅ 专业报告生成成功！")
                
                # 显示报告预览
                with st.expander("📋 点击查看报告详细内容", expanded=True):
                    st.text_area(
                        "报告内容预览",
                        report_content,
                        height=400,
                        key="report_preview"
                    )
                
                # 下载按钮
                st.download_button(
                    label="📥 下载详细报告",
                    data=report_content.encode('utf-8'),
                    file_name=filename,
                    mime="text/plain",
                    help="下载后可另存为.txt或.pdf格式",
                    type="primary"
                )
            else:
                st.error("❌ 报告生成失败，请重试或联系技术支持")
    
    st.markdown("---")
    
    # 重新测试按钮
    if st.button("🔄 重新开始测试", type="secondary"):
        st.session_state.step = 1
        st.session_state.answers = {}
        st.session_state.total = 0
        st.rerun()

# ===== 页脚信息 =====
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray;'>
    <small>
        💡 温馨提示：本测试基于抑郁自评量表(SDS)，结果仅供参考<br>
        📞 心理援助热线：400-161-9995（24小时）| 如有紧急情况请及时寻求专业帮助
    </small>
</div>
""", unsafe_allow_html=True)

# ===== 侧边栏信息 =====
with st.sidebar:
    st.header("ℹ️ 量表说明")
    st.markdown("""
    **抑郁自评量表(SDS)：**
    - 20个题目，4级评分
    - 10个反向计分题目
    - 标准分=原始分×1.25
    
    **评分标准：**
    - <53分：正常范围
    - 53-62分：轻度抑郁
    - 63-72分：中度抑郁
    - ≥73分：重度抑郁
    
    **注意事项：**
    - 根据最近一周的感受选择
    - 反向计分题目已自动处理
    - 结果不能作为临床诊断依据
    """)
    
    st.markdown("---")
    st.markdown("**开发者：** 心理健康测评平台")
    st.markdown("**版本：** SDS v1.0")