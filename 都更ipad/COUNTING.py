import streamlit as st
import pandas as pd

# 頁面配置：設為寬版，適合 iPad 橫放
st.set_page_config(layout="wide", page_title="iPad 家法計算器")

# 強制調整字體大小與按鈕美化的 CSS
st.markdown("""
    <style>
    button {
        height: 80px !important;
        width: 100% !important;
        font-size: 24px !important;
        font-weight: bold !important;
        border-radius: 10px !important;
    }
    .stMarkdown p {
        font-size: 26px !important;
        font-weight: bold;
    }
    .record-text {
        font-family: 'Courier New', Courier, monospace;
        font-size: 20px;
        white-space: nowrap;
        border-bottom: 1px solid #ddd;
        padding: 5px 0;
    }
    .price-tag {
        float: right;
        color: red;
    }
    </style>
    """, unsafe_allow_html=True)

# 1. 讀取資料
@st.cache_data
def load_data():
    try:
        return pd.read_excel('price.xlsx', index_col=0)
    except:
        # 若無檔案則建立模擬資料供測試
        df = pd.DataFrame({
            f'A{i}': [100+i*10 for _ in range(16)] for i in range(1, 7)
        }, index=[f'{i}B' for i in range(18, 2, -1)])
        return df

df = load_data()

# 初始化狀態
if 'total_sum' not in st.session_state:
    st.session_state.total_sum = 0
if 'current_round' not in st.session_state:
    st.session_state.current_round = []
if 'history_records' not in st.session_state:
    st.session_state.history_records = []
if 'sel_a' not in st.session_state:
    st.session_state.sel_a = None
if 'sel_b' not in st.session_state:
    st.session_state.sel_b = None

# --- UI 佈局 ---
col_a, col_b, col_rec = st.columns([1, 2, 3])

# [A 欄按鈕]
with col_a:
    st.subheader("A 欄")
    for a_name in df.columns:
        if st.button(a_name, key=f"btn_{a_name}", 
                     type="primary" if st.session_state.sel_a == a_name else "secondary"):
            st.session_state.sel_a = a_name

# [B 列按鈕] - 自動換列排版
with col_b:
    st.subheader("B 列")
    # 每行排 3 個按鈕，適合 iPad 寬度
    b_names = list(df.index)
    for i in range(0, len(b_names), 3):
        rows = st.columns(3)
        for j, b_name in enumerate(b_names[i:i+3]):
            if rows[j].button(b_name, key=f"btn_{b_name}",
                              type="primary" if st.session_state.sel_b == b_name else "secondary"):
                st.session_state.sel_b = b_name

# [右側歷史紀錄]
with col_rec:
    st.subheader("歷史紀錄存檔")
    # 建立一個有固定高度的容器
    record_container = st.container(height=500)
    with record_container:
        for rec in st.session_state.history_records:
            st.markdown(f"""
                <div class="record-text">
                    {rec['items']} 
                    <span class="price-tag">| 總價: {rec['price']}</span>
                </div>
            """, unsafe_allow_html=True)

# --- 中間資訊與功能按鈕 ---
st.divider()

curr_col, sum_col = st.columns(2)
with curr_col:
    display_text = " + ".join(st.session_state.current_round) if st.session_state.current_round else "尚未選擇"
    st.markdown(f"**當前選擇：** <span style='color:blue'>{display_text}</span>", unsafe_allow_html=True)

with sum_col:
    st.markdown(f"<h1 style='text-align: right; color: red;'>當前總計: {st.session_state.total_sum}</h1>", unsafe_allow_html=True)

# 最下方功能按鈕
btn_col1, btn_col2, btn_col3 = st.columns(3)

if btn_col1.button("➕ 加入計算", use_container_width=True):
    if st.session_state.sel_a and st.session_state.sel_b:
        val = df.loc[st.session_state.sel_b, st.session_state.sel_a]
        st.session_state.total_sum += val
        st.session_state.current_round.append(f"{st.session_state.sel_a}{st.session_state.sel_b}")
        # 加入後清除選取狀態
        st.session_state.sel_a = None
        st.session_state.sel_b = None
        st.rerun()
    else:
        st.warning("請先選好 A 與 B")

if btn_col2.button("💾 紀錄並重開", use_container_width=True):
    if st.session_state.current_round:
        st.session_state.history_records.append({
            "items": " + ".join(st.session_state.current_round),
            "price": st.session_state.total_sum
        })
        st.session_state.total_sum = 0
        st.session_state.current_round = []
        st.rerun()

if btn_col3.button("🗑️ 清除當前", use_container_width=True):
    st.session_state.total_sum = 0
    st.session_state.current_round = []
    st.session_state.sel_a = None
    st.session_state.sel_b = None
    st.rerun()
